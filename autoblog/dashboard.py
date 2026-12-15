from __future__ import annotations

import os
import re
import secrets
import threading
from pathlib import Path
from typing import Any

from autoblog.config import load_config
from autoblog.state import create_state_store


PROFILE_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,48}$")


def discover_profiles(config_root: str | Path = "config") -> list[dict[str, str]]:
    root = Path(config_root)
    found: list[dict[str, str]] = []
    default_path = root / "settings.yml"
    if default_path.is_file():
        found.append({"id": "default", "path": str(default_path)})
    profiles_dir = root / "profiles"
    if profiles_dir.is_dir():
        for path in sorted(profiles_dir.glob("*.yml")):
            if PROFILE_RE.fullmatch(path.stem):
                found.append({"id": path.stem, "path": str(path)})
    return found


def _profile_path(profile_id: str, config_root: str | Path) -> Path:
    if not PROFILE_RE.fullmatch(profile_id):
        raise ValueError("Invalid publication profile identifier.")
    root = Path(config_root)
    path = root / "settings.yml" if profile_id == "default" else root / "profiles" / f"{profile_id}.yml"
    resolved = path.resolve()
    allowed_root = root.resolve()
    if allowed_root not in resolved.parents and resolved != allowed_root:
        raise ValueError("Publication profile path is outside the configuration directory.")
    if not resolved.is_file():
        raise FileNotFoundError(f"Publication profile not found: {profile_id}")
    return resolved


def create_app(token: str | None = None, config_root: str | Path = "config"):
    try:
        from fastapi import BackgroundTasks, FastAPI, HTTPException, Request, Response
        from fastapi.responses import HTMLResponse
    except ImportError as exc:
        raise RuntimeError("Install the dashboard extra: pip install 'cloudexify-autoblog[dashboard]'.") from exc

    # FastAPI resolves postponed annotations against the endpoint module globals.
    globals().update({"BackgroundTasks": BackgroundTasks, "Request": Request, "Response": Response})

    dashboard_token = token or os.getenv("AUTOBLOG_DASHBOARD_TOKEN", "").strip()
    if not dashboard_token:
        dashboard_token = secrets.token_urlsafe(32)

    app = FastAPI(title="Cloudexify AutoBlog Dashboard", docs_url=None, redoc_url=None)
    jobs: dict[str, dict[str, Any]] = {}
    active_profiles: set[str] = set()
    lock = threading.Lock()

    def require_session(request: Request) -> None:
        session_token = request.cookies.get("autoblog_dashboard_session", "")
        if not session_token or not secrets.compare_digest(session_token, dashboard_token):
            raise HTTPException(status_code=401, detail="Dashboard login required.")

    def load_profile(profile_id: str):
        path = _profile_path(profile_id, config_root)
        return path, load_config(path)

    def execute_job(job_id: str, profile_id: str, cfg: dict, topic: str | None, dry_run: bool) -> None:
        jobs[job_id].update({"status": "running"})
        try:
            from autoblog.pipeline import run

            result = run(cfg, topic, dry_run=dry_run)
            jobs[job_id].update({"status": "completed", "result": result})
        except Exception as exc:
            jobs[job_id].update({"status": "failed", "error": f"{type(exc).__name__}: {exc}"})
        finally:
            with lock:
                active_profiles.discard(profile_id)

    @app.get("/", response_class=HTMLResponse)
    async def index():
        return HTMLResponse(_DASHBOARD_HTML)

    @app.post("/api/login")
    async def login(request: Request, response: Response):
        try:
            payload = await request.json()
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid login request.")
        supplied = str(payload.get("token", "")) if isinstance(payload, dict) else ""
        if not secrets.compare_digest(supplied, dashboard_token):
            raise HTTPException(status_code=401, detail="Invalid dashboard token.")
        response.set_cookie(
            "autoblog_dashboard_session",
            dashboard_token,
            httponly=True,
            secure=request.url.scheme == "https",
            samesite="strict",
            max_age=43200,
        )
        return {"authenticated": True}

    @app.post("/api/logout")
    async def logout(response: Response):
        response.delete_cookie("autoblog_dashboard_session")
        return {"authenticated": False}

    @app.get("/api/profiles")
    async def profiles(request: Request):
        require_session(request)
        results = []
        for profile in discover_profiles(config_root):
            try:
                cfg = load_config(profile["path"])
                results.append({
                    "id": profile["id"],
                    "name": cfg["app"]["name"],
                    "niche": cfg["app"]["niche"],
                    "audience": cfg["app"]["audience"],
                    "publish_mode": cfg["app"]["publish_mode"],
                    "platform": cfg["publishing"].get("platform", "blogger"),
                    "state_backend": cfg.get("state", {}).get("backend", "local"),
                    "categories": cfg["content"]["categories"],
                    "valid": True,
                })
            except Exception as exc:
                results.append({"id": profile["id"], "valid": False, "error": str(exc)})
        return {"profiles": results}

    @app.get("/api/profiles/{profile_id}/history")
    async def history(profile_id: str, request: Request):
        require_session(request)
        try:
            _, cfg = load_profile(profile_id)
            entries = create_state_store(cfg).entries()
            return {"entries": entries[-50:][::-1]}
        except (ValueError, FileNotFoundError, RuntimeError) as exc:
            raise HTTPException(status_code=400, detail=str(exc))

    @app.post("/api/profiles/{profile_id}/run")
    async def start_run(profile_id: str, request: Request, background_tasks: BackgroundTasks):
        require_session(request)
        try:
            _, cfg = load_profile(profile_id)
            payload = await request.json()
        except (ValueError, FileNotFoundError) as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="Run request must be a JSON object.")
        topic = str(payload.get("topic", "")).strip() or None
        dry_run = payload.get("dry_run", True)
        if not isinstance(dry_run, bool):
            raise HTTPException(status_code=400, detail="dry_run must be true or false.")
        if not dry_run and cfg["app"]["publish_mode"] == "live":
            if payload.get("confirm_live") != "PUBLISH LIVE":
                raise HTTPException(status_code=400, detail="Type PUBLISH LIVE to confirm public publishing.")
        with lock:
            if profile_id in active_profiles:
                raise HTTPException(status_code=409, detail="A run is already active for this profile.")
            active_profiles.add(profile_id)
        job_id = secrets.token_hex(8)
        jobs[job_id] = {"id": job_id, "profile_id": profile_id, "status": "queued"}
        background_tasks.add_task(execute_job, job_id, profile_id, cfg, topic, dry_run)
        return {"job_id": job_id, "status": "queued"}

    @app.get("/api/jobs/{job_id}")
    async def get_job(job_id: str, request: Request):
        require_session(request)
        job = jobs.get(job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")
        return job

    app.state.dashboard_token = dashboard_token
    app.state.config_root = Path(config_root)
    return app


def serve_dashboard(host: str = "127.0.0.1", port: int = 8787) -> None:
    try:
        import uvicorn
    except ImportError as exc:
        raise RuntimeError("Install the dashboard extra: pip install 'cloudexify-autoblog[dashboard]'.") from exc
    local_hosts = {"127.0.0.1", "localhost", "::1"}
    if host not in local_hosts:
        raise RuntimeError("The dashboard is local-only. Use an SSH tunnel for remote access; do not expose it publicly.")
    configured_token = os.getenv("AUTOBLOG_DASHBOARD_TOKEN", "").strip()
    app = create_app(configured_token or None)
    print(f"AutoBlog dashboard: http://{host}:{port}")
    if not configured_token:
        print(f"Dashboard login token (shown once): {app.state.dashboard_token}")
    uvicorn.run(app, host=host, port=port, log_level="info")


_DASHBOARD_HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cloudexify AutoBlog Dashboard</title>
<style>
:root{color-scheme:light;--ink:#10243a;--muted:#637487;--line:#dce5ec;--brand:#1457a6;--bg:#f4f7fa}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}
header{background:#fff;border-bottom:1px solid var(--line);padding:20px 5vw;display:flex;justify-content:space-between;align-items:center}
main{max-width:1100px;margin:32px auto;padding:0 20px}.panel{background:#fff;border:1px solid var(--line);border-radius:14px;padding:22px;margin-bottom:18px;box-shadow:0 4px 18px #10243a0a}
h1{font-size:21px;margin:0}h2{font-size:17px;margin:0 0 14px}p,.muted{color:var(--muted)}
input,select,textarea{width:100%;border:1px solid #c8d4df;border-radius:8px;padding:11px;font:inherit;background:#fff;color:var(--ink)}
textarea{min-height:90px;resize:vertical}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}
button{border:0;border-radius:8px;background:var(--brand);color:white;padding:10px 16px;font:600 14px system-ui;cursor:pointer}
button.secondary{background:#e8eef5;color:var(--ink)}button:disabled{opacity:.5;cursor:not-allowed}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.row label{display:flex;align-items:center;gap:8px}.row input[type=checkbox]{width:auto}
.hidden{display:none}.status{padding:10px;border-radius:8px;background:#eef4fa;margin-top:12px;white-space:pre-wrap}
table{width:100%;border-collapse:collapse}th,td{text-align:left;border-bottom:1px solid var(--line);padding:9px;font-size:13px}
#login{max-width:430px;margin:10vh auto}.pill{font-size:12px;color:#24517c;background:#eaf2fb;border-radius:30px;padding:4px 9px}
</style></head>
<body>
<header><h1>Cloudexify AutoBlog</h1><span class="pill">Local multi-publication control</span></header>
<main>
<section id="login" class="panel"><h2>Dashboard login</h2><p>Enter the token printed by the dashboard process or set in AUTOBLOG_DASHBOARD_TOKEN.</p>
<input id="token" type="password" autocomplete="current-password" placeholder="Dashboard token"><div class="row" style="margin-top:12px"><button id="loginBtn">Unlock dashboard</button></div><div id="loginStatus" class="status hidden"></div></section>
<section id="app" class="hidden">
<div class="panel"><div class="row" style="justify-content:space-between"><h2>Publication profiles</h2><button class="secondary" id="refreshBtn">Refresh</button></div>
<div class="grid"><div><label for="profile">Select publication</label><select id="profile"></select></div><div id="profileInfo" class="muted">Choose a profile to inspect its configuration.</div></div>
<p class="muted">Create profiles with: autoblog init --config config/profiles/name.yml. Keep profile YAML files private.</p></div>
<div class="panel"><h2>Run AutoBlog</h2><label for="topic">Topic (optional when RSS research is enabled)</label><textarea id="topic" placeholder="Enter a topic or leave blank to use RSS feeds"></textarea>
<div class="row" style="margin-top:12px"><label><input id="dryRun" type="checkbox" checked> Dry run (preview only)</label><button id="runBtn">Run selected profile</button><button class="secondary" id="logoutBtn">Lock dashboard</button></div>
<div id="runStatus" class="status hidden"></div></div>
<div class="panel"><h2>Recent publication history</h2><div id="history" class="muted">Select a profile to load history.</div></div>
</section></main>
<script>
const el=id=>document.getElementById(id);let selected=null;let selectedProfile=null;
async function api(path,options={}){const r=await fetch(path,{credentials:"same-origin",headers:{"Content-Type":"application/json",...(options.headers||{})},...options});const d=await r.json().catch(()=>({detail:r.statusText}));if(!r.ok)throw new Error(d.detail||"Request failed");return d}
function status(id,message){el(id).textContent=message;el(id).classList.remove("hidden")}
async function loadProfiles(){const d=await api("/api/profiles");const select=el("profile");select.replaceChildren();for(const p of d.profiles){const o=new Option(p.valid?p.name+" ("+p.id+")":p.id+" — invalid",p.id);o.disabled=!p.valid;select.add(o)}if(select.options.length){selected=select.value;await selectProfile()}else{el("profileInfo").textContent="No profile found. Run autoblog init to create config/settings.yml."}}
async function selectProfile(){selected=el("profile").value;const d=await api("/api/profiles");const p=d.profiles.find(x=>x.id===selected);selectedProfile=p||null;el("profileInfo").textContent=p?p.niche+" · "+p.audience+" · "+p.platform+" · "+p.publish_mode+" · state: "+p.state_backend:"";await loadHistory()}
async function loadHistory(){const d=await api("/api/profiles/"+encodeURIComponent(selected)+"/history");const host=el("history");host.replaceChildren();if(!d.entries.length){host.textContent="No recorded publications yet.";return}const table=document.createElement("table");table.innerHTML="<thead><tr><th>Title</th><th>Status</th><th>Updated</th><th>URL</th></tr></thead>";const body=document.createElement("tbody");for(const x of d.entries){const tr=document.createElement("tr");for(const value of [x.title||"",x.status||"",x.updated_at||"",x.url||""]){const td=document.createElement("td");td.textContent=value;tr.append(td)}body.append(tr)}table.append(body);host.append(table)}
el("loginBtn").onclick=async()=>{try{await api("/api/login",{method:"POST",body:JSON.stringify({token:el("token").value})});el("login").classList.add("hidden");el("app").classList.remove("hidden");await loadProfiles()}catch(e){status("loginStatus",e.message)}};
el("refreshBtn").onclick=()=>loadProfiles().catch(e=>status("runStatus",e.message));
el("profile").onchange=()=>selectProfile().catch(e=>status("runStatus",e.message));
el("runBtn").onclick=async()=>{try{if(!selected)throw new Error("Select a valid publication profile.");let confirmLive="";if(!el("dryRun").checked&&selectedProfile&&selectedProfile.publish_mode==="live"){confirmLive=window.prompt("Type PUBLISH LIVE to confirm public publishing:")||"";if(confirmLive!=="PUBLISH LIVE")return}const d=await api("/api/profiles/"+encodeURIComponent(selected)+"/run",{method:"POST",body:JSON.stringify({topic:el("topic").value,dry_run:el("dryRun").checked,confirm_live:confirmLive})});status("runStatus","Job "+d.job_id+" queued.");let done=false;while(!done){await new Promise(r=>setTimeout(r,1500));const job=await api("/api/jobs/"+d.job_id);status("runStatus",JSON.stringify(job,null,2));done=["completed","failed"].includes(job.status)}await loadHistory()}catch(e){status("runStatus",e.message)}};
el("logoutBtn").onclick=async()=>{await api("/api/logout",{method:"POST"});el("app").classList.add("hidden");el("login").classList.remove("hidden");el("token").value=""};
</script></body></html>"""

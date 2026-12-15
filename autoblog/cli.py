from __future__ import annotations

import argparse
import getpass
import json
import os
import shutil
import sys
from importlib.resources import files
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

from autoblog import __version__
from autoblog.config import ConfigError, load_config
from autoblog.notify import DiscordNotifier
from autoblog.pipeline import run


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="autoblog", description="Research, write, validate and publish blog content.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command")

    init = commands.add_parser("init", help="Set up a publication with a guided wizard.")
    init.add_argument("--config", default="config/settings.yml")
    init.add_argument("--force", action="store_true", help="Replace an existing configuration file.")
    init.add_argument("--defaults", action="store_true", help="Create starter files without interactive prompts.")

    validate = commands.add_parser("validate", help="Validate the publication configuration.")
    validate.add_argument("--config", default="config/settings.yml")

    execute = commands.add_parser("run", help="Run one research and publishing cycle.")
    execute.add_argument("--config", default="config/settings.yml")
    execute.add_argument("--topic", help="Manual topic; omit to select a topic from RSS feeds.")
    execute.add_argument("--dry-run", action="store_true", help="Generate a local preview without publishing.")
    execute.add_argument("--live", action="store_true", help="Override publish mode and publish publicly.")
    execute.add_argument("--no-notify", action="store_true", help="Disable Discord notifications for this run.")

    dashboard = commands.add_parser("dashboard", help="Open the local multi-publication dashboard.")
    dashboard.add_argument("--host", default="127.0.0.1")
    dashboard.add_argument("--port", type=int, default=8787)
    return parser


def _ask(label: str, default: str) -> str:
    answer = input(f"{label} [{default}]: ").strip()
    return answer or default


def _ask_choice(label: str, choices: list[str], default: str) -> str:
    options = ", ".join(choices)
    while True:
        answer = input(f"{label} ({options}) [{default}]: ").strip().lower()
        if not answer:
            return default
        if answer.isdigit() and 1 <= int(answer) <= len(choices):
            return choices[int(answer) - 1]
        if answer in choices:
            return answer
        print(f"Choose one of: {options}.")


def _ask_int(label: str, default: int, minimum: int) -> int:
    while True:
        answer = input(f"{label} [{default}]: ").strip()
        if not answer:
            return default
        try:
            value = int(answer)
        except ValueError:
            print("Enter a whole number.")
            continue
        if value < minimum:
            print(f"Value must be at least {minimum}.")
            continue
        return value


def _ask_id_mapping(label: str, required_names: list[str], current: dict[str, Any]) -> dict[str, int]:
    while True:
        default = ", ".join(f"{name}={current[name]}" for name in required_names if name in current)
        answer = input(f"{label} (Name=ID, comma-separated) [{default}]: ").strip()
        if not answer:
            missing = [name for name in required_names if name not in current]
            if not missing:
                return {name: int(current[name]) for name in required_names}
            print("Provide an ID for every category: " + ", ".join(missing))
            continue
        mapping: dict[str, int] = {}
        try:
            for item in answer.split(","):
                name, raw_id = item.split("=", 1)
                mapping[name.strip()] = int(raw_id.strip())
            if any(not name or item_id < 1 for name, item_id in mapping.items()):
                raise ValueError
        except ValueError:
            print("Use category=positive_integer pairs, for example Guides=3, News=5.")
            continue
        missing = [name for name in required_names if name not in mapping]
        if missing:
            print("Provide an ID for every category: " + ", ".join(missing))
            continue
        return mapping


def _save_provider_key(env_target: Path, provider: str) -> None:
    key_name = "GEMINI_API_KEY" if provider == "gemini" else "ANTHROPIC_API_KEY"
    provider_label = "Gemini" if provider == "gemini" else "Anthropic"
    if not sys.stdin.isatty():
        print(f"Add your {provider_label} API key later in {env_target}.")
        return
    try:
        key = getpass.getpass(f"{provider_label} API key (leave blank to add it later): ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nSkipping API key; you can add it later.")
        return
    if not key:
        print("Skipped API key.")
        return
    current = env_target.read_text(encoding="utf-8") if env_target.exists() else ""
    lines = [line for line in current.splitlines() if not line.startswith(f"{key_name}=")]
    lines.append(f"{key_name}={key}")
    env_target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    try:
        env_target.chmod(0o600)
    except OSError:
        pass
    print(f"Saved {provider_label} API key in the private .env file.")


def _init_config(path: str, force: bool, defaults: bool = False) -> int:
    target = Path(path)
    if target.exists() and not force:
        print(f"Config already exists: {target} (use --force to replace it)")
        return 2
    target.parent.mkdir(parents=True, exist_ok=True)
    template = files("autoblog").joinpath("templates/settings.example.yml").read_text(encoding="utf-8")
    config: dict[str, Any] = yaml.safe_load(template)

    env_target = Path(".env")
    if not env_target.exists():
        shutil.copyfile(files("autoblog").joinpath("templates/env.example"), env_target)
        try:
            env_target.chmod(0o600)
        except OSError:
            pass
        print("Created private .env file.")
    else:
        print("Kept existing .env file unchanged.")

    if not defaults and sys.stdin.isatty():
        print("\nCloudexify AutoBlog setup")
        print("Press Enter to keep any value shown in brackets. Publishing starts in safe draft mode.\n")
        app = config["app"]
        content = config["content"]
        llm = config["llm"]
        app["name"] = _ask("Publication name", app["name"])
        app["niche"] = _ask("Main topic / niche", app["niche"])
        app["audience"] = _ask("Who are your readers?", app["audience"])
        app["language"] = _ask("Article language", app["language"])
        app["timezone"] = _ask("Timezone", app["timezone"])
        content["tone"] = _ask("Writing tone", content["tone"])
        content["default_category"] = _ask("Default article category", content["default_category"])
        categories = _ask("Allowed categories (comma-separated)", ", ".join(content["categories"]))
        content["categories"] = [item.strip() for item in categories.split(",") if item.strip()]
        if content["default_category"] not in content["categories"]:
            content["categories"].insert(0, content["default_category"])
        content["article_type"] = _ask_choice(
            "Article type", ["evergreen", "news", "analysis", "how-to", "review"],
            str(content.get("article_type", "evergreen")),
        )
        content["min_words"] = _ask_int("Minimum article words", int(content["min_words"]), 100)
        content["max_words"] = _ask_int("Maximum article words", int(content["max_words"]), content["min_words"])
        default_models = {"gemini": "gemini-3.5-flash-lite", "anthropic": "claude-haiku-4-5"}
        previous_provider = llm.get("provider", "gemini")
        llm["provider"] = _ask_choice("Primary AI provider", ["gemini", "anthropic"], previous_provider)
        provider_label = "Gemini" if llm["provider"] == "gemini" else "Anthropic"
        primary_default = llm.get("model", "") if llm["provider"] == previous_provider else default_models[llm["provider"]]
        llm["model"] = _ask(f"{provider_label} model ID", primary_default or default_models[llm["provider"]])
        fallback = llm.setdefault("fallback", {"enabled": False, "provider": "anthropic", "model": ""})
        fallback["enabled"] = _ask_choice(
            "Enable automatic AI provider fallback", ["no", "yes"],
            "yes" if fallback.get("enabled", False) else "no",
        ) == "yes"
        if fallback["enabled"]:
            available_fallbacks = [item for item in ("gemini", "anthropic") if item != llm["provider"]]
            previous_fallback_provider = fallback.get("provider")
            fallback_default_provider = previous_fallback_provider if previous_fallback_provider in available_fallbacks else available_fallbacks[0]
            fallback["provider"] = _ask_choice("Fallback provider", available_fallbacks, fallback_default_provider)
            fallback_label = "Gemini" if fallback["provider"] == "gemini" else "Anthropic"
            fallback_model_default = fallback.get("model", "") if fallback["provider"] == previous_fallback_provider else ""
            fallback["model"] = _ask(
                f"{fallback_label} fallback model ID",
                fallback_model_default or default_models[fallback["provider"]],
            )

        state = config.setdefault("state", {})
        state["backend"] = _ask_choice("State storage backend", ["local", "supabase"], state.get("backend", "local"))
        if state["backend"] == "supabase":
            supabase = state.setdefault("supabase", {})
            supabase["blog_key"] = _ask("Supabase blog key", supabase.get("blog_key", "main-publication"))
            supabase["table"] = _ask("Supabase state table", supabase.get("table", "autoblog_state"))

        images = config.setdefault("images", {})
        images["mode"] = _ask_choice("Cover image mode", ["none", "cloudflare", "wikimedia"], images.get("mode", "none"))
        if images["mode"] == "cloudflare":
            images["model"] = _ask("Cloudflare image model", images.get("model", "@cf/black-forest-labs/flux-2-dev"))

        publishing = config.setdefault("publishing", {})
        publishing["platform"] = _ask_choice(
            "Publishing platform", ["blogger", "wordpress"], publishing.get("platform", "blogger")
        )
        if publishing["platform"] == "wordpress":
            wordpress = publishing.setdefault("wordpress", {})
            wordpress["category_ids"] = _ask_id_mapping(
                "WordPress category IDs", content["categories"], wordpress.get("category_ids", {})
            )
        app["publish_mode"] = _ask_choice("Publishing mode", ["draft", "live"], app.get("publish_mode", "draft"))
        if app["publish_mode"] == "live":
            print("WARNING: live mode can publish publicly.")
            confirmation = input("Type LIVE to confirm public publishing: ").strip()
            if confirmation != "LIVE":
                app["publish_mode"] = "draft"
                print("Confirmation not received; kept safe draft mode.")
        _save_provider_key(env_target, llm["provider"])
        if fallback["enabled"]:
            _save_provider_key(env_target, fallback["provider"])
    else:
        print("Created starter configuration without interactive prompts.")

    target.write_text(yaml.safe_dump(config, sort_keys=False, allow_unicode=True), encoding="utf-8")
    print(f"Created {target}")
    print("\nNext steps:")
    print(f"  1. Review settings: {target}")
    print(f"  2. Add the selected AI provider API key to {env_target} if you skipped it.")
    next_step = 3
    if config.get("publishing", {}).get("platform") == "wordpress":
        print(f"  {next_step}. Add WORDPRESS_SITE_URL, WORDPRESS_USERNAME and WORDPRESS_APP_PASSWORD to {env_target}.")
        next_step += 1
    if config.get("state", {}).get("backend") == "supabase":
        print(f"  {next_step}. Add SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY to {env_target}.")
        next_step += 1
    print(f"  {next_step}. Run: autoblog validate")
    print("  {}. Preview: autoblog run --topic \"Your first article topic\" --dry-run".format(next_step + 1))
    return 0


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw and raw[0] not in {"init", "validate", "run", "dashboard", "-h", "--help", "--version"}:
        raw.insert(0, "run")
    if not raw:
        raw = ["--help"]
    parser = _parser()
    args = parser.parse_args(raw)

    if args.command == "init":
        return _init_config(args.config, args.force, args.defaults)
    if args.command == "dashboard":
        try:
            from autoblog.dashboard import serve_dashboard

            serve_dashboard(args.host, args.port)
            return 0
        except (RuntimeError, OSError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    if args.command == "validate":
        try:
            cfg = load_config(args.config)
            print(f"Configuration valid: {args.config}")
            print(f"Publication: {cfg['app']['name']} · Niche: {cfg['app']['niche']}")
            return 0
        except (ConfigError, OSError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    if args.command != "run":
        parser.print_help()
        return 0

    notifier = DiscordNotifier()
    notify = not args.no_notify
    try:
        cfg = load_config(args.config)
        if args.live:
            cfg["app"]["publish_mode"] = "live"
        dry_run = args.dry_run or os.getenv("AUTO_BLOG_DRY_RUN", "").lower() in {"1", "true", "yes"}
        result = run(cfg, args.topic, dry_run=dry_run)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        if notify:
            try:
                notifier.send(result["title"], result["status"], result)
            except Exception as exc:
                print(f"WARNING: Discord notification failed: {exc}", file=sys.stderr)
        return 0
    except (ConfigError, RuntimeError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        if notify:
            try:
                notifier.send("AutoBlog run failed", "failed", {"error": str(exc)})
            except Exception as notify_exc:
                print(f"WARNING: Discord notification failed: {notify_exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

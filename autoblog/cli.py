from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from importlib.resources import files
from pathlib import Path

from dotenv import load_dotenv

from autoblog import __version__
from autoblog.config import ConfigError, load_config
from autoblog.notify import DiscordNotifier
from autoblog.pipeline import run


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="autoblog", description="Research, write, validate and publish blog content.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command")

    init = commands.add_parser("init", help="Create starter configuration and local environment files.")
    init.add_argument("--config", default="config/settings.yml")
    init.add_argument("--force", action="store_true", help="Replace an existing configuration file.")

    validate = commands.add_parser("validate", help="Validate the publication configuration.")
    validate.add_argument("--config", default="config/settings.yml")

    execute = commands.add_parser("run", help="Run one research and publishing cycle.")
    execute.add_argument("--config", default="config/settings.yml")
    execute.add_argument("--topic", help="Manual topic; omit to select a topic from RSS feeds.")
    execute.add_argument("--dry-run", action="store_true", help="Generate a local preview without publishing.")
    execute.add_argument("--live", action="store_true", help="Override publish mode and publish publicly.")
    execute.add_argument("--no-notify", action="store_true", help="Disable Discord notifications for this run.")
    return parser


def _init_config(path: str, force: bool) -> int:
    target = Path(path)
    if target.exists() and not force:
        print(f"Config already exists: {target} (use --force to replace it)")
        return 2
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(files("autoblog").joinpath("templates/settings.example.yml"), target)
    env_target = Path(".env")
    if not env_target.exists():
        shutil.copyfile(files("autoblog").joinpath("templates/env.example"), env_target)
        try:
            env_target.chmod(0o600)
        except OSError:
            pass
        print("Created .env with empty placeholders (permissions set to owner-only where supported).")
    else:
        print("Kept existing .env file unchanged.")
    print(f"Created {target}")
    print("Next: edit config/.env, then run: autoblog validate")
    return 0


def main(argv: list[str] | None = None) -> int:
    load_dotenv()
    raw = list(sys.argv[1:] if argv is None else argv)
    if raw and raw[0] not in {"init", "validate", "run", "-h", "--help", "--version"}:
        raw.insert(0, "run")
    if not raw:
        raw = ["--help"]
    parser = _parser()
    args = parser.parse_args(raw)

    if args.command == "init":
        return _init_config(args.config, args.force)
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

from __future__ import annotations

import argparse
import json
import os

from autoblog.config import ConfigError, load_config
from autoblog.pipeline import run


def main() -> int:
    parser = argparse.ArgumentParser(description="Research, write, validate and publish a blog article.")
    parser.add_argument("--config", default="config/settings.yml")
    parser.add_argument("--topic", help="Explicit topic; if omitted, an RSS candidate is selected.")
    parser.add_argument("--dry-run", action="store_true", help="Generate and validate without publishing.")
    parser.add_argument("--live", action="store_true", help="Allow live publishing for this invocation.")
    args = parser.parse_args()
    try:
        cfg = load_config(args.config)
        if args.live:
            cfg["app"]["publish_mode"] = "live"
        dry_run = args.dry_run or os.getenv("PUBLISH_MODE", cfg["app"]["publish_mode"]) == "dry-run"
        result = run(cfg, args.topic, dry_run=dry_run)
        print(json.dumps(result, indent=2))
        return 0
    except (ConfigError, RuntimeError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

"""Offline instrumentation. No default paths to private records and no API calls."""
import argparse

from .demo import demo
from .evidence import encode, require
from .imports import collect


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--demo", action="store_true", help="public and disposable synthetic evidence")
    parser.add_argument("--journal", help="controller event JSONL")
    parser.add_argument("--policy", help="independent verification policy JSON")
    parser.add_argument("--artifact", help="delivered artifact bytes")
    parser.add_argument("--codex-export", help="explicitly authorized Codex rollout JSONL")
    parser.add_argument("--authorized-session", action="store_true", help="confirm authorization for this export")
    parser.add_argument("--github-export", help="GitHub PR evidence JSON")
    parser.add_argument("--local-export", help="local API response JSONL")
    args = vars(parser.parse_args())
    use_demo = args.pop("demo")
    if args["codex_export"] and not args["authorized_session"]:
        parser.error("Codex export requires --authorized-session before reading")
    try:
        require(not use_demo or not any(args.values()), "demo_only")
        result = demo() if use_demo else collect(**args)
        print(encode(result))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError, OverflowError):
        # Never include file contents, paths, provider errors or decoded values.
        parser.error("invalid or unavailable evidence, check input schemas and source scope")


if __name__ == "__main__":
    main()

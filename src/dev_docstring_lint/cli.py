"""CLI for dev-docstring-lint."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import lint_file


def build_parser():
    p = argparse.ArgumentParser(
        prog="dev-docstring-lint", description="Lint Google/NumPy docstrings."
    )
    p.add_argument("paths", nargs="+", type=Path)
    p.add_argument("--format", choices=["text", "json"], default="text")
    p.add_argument("--fail-on-issues", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        all_issues = []
        for path in args.paths:
            targets = sorted(path.rglob("*.py")) if path.is_dir() else [path]
            for target in targets:
                for issue in lint_file(target):
                    all_issues.append({**issue, "file": str(target)})
        if args.format == "json":
            print(json.dumps(all_issues, indent=2))
        else:
            for issue in all_issues:
                print(f"{issue['where']}: {issue['issue']} ({issue['detail']})")
            print(f"issues: {len(all_issues)}")
        return 1 if args.fail_on_issues and all_issues else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

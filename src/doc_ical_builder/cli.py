"""CLI for doc-ical-builder."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_calendar, expand_rrule, parse_calendar


def build_parser():
    p = argparse.ArgumentParser(
        prog="doc-ical-builder", description="Build and inspect iCalendar files."
    )
    sub = p.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build", help="build a calendar from events JSON")
    build.add_argument("events", type=Path)
    build.add_argument("--output", "-o", type=Path, default=None)
    inspect_cmd = sub.add_parser("inspect", help="parse an .ics file to JSON")
    inspect_cmd.add_argument("ics", type=Path)
    inspect_cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "build":
            events = json.loads(args.events.read_text(encoding="utf-8"))
            if isinstance(events, dict):
                events = events.get("events", [])
            text = build_calendar(events)
            if args.output:
                args.output.write_text(text, encoding="utf-8", newline="")
                print(f"wrote {len(events)} events")
            else:
                sys.stdout.write(text)
            return 0
        events = parse_calendar(args.ics.read_text(encoding="utf-8"))
        for event in events:
            if event.get("RRULE") and event.get("DTSTART"):
                event["_expanded"] = [
                    d.isoformat() for d in expand_rrule(event["DTSTART"], event["RRULE"])
                ]
        print(json.dumps(events, indent=2) if args.json else events)
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

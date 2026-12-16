# doc-ical-builder

RFC-5545 `.ics` calendar generator and parser with text escaping, 75-octet line folding, and RRULE expansion (DAILY/WEEKLY/MONTHLY). Built with Python for document parsing, diffing, and publishing, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Calendar interoperability lives in the boring details: escaping, folding, UTC stamps. This builder gets them right and expands recurrence rules for inspection.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Build a calendar from events JSON:

```bash
doc-ical-builder build events.json --output cal.ics
```

3. Inspect/expand an .ics file:

```bash
doc-ical-builder inspect cal.ics --json
```

## Architecture

Text values escape backslash/semicolon/comma/newlines; lines fold at 75 octets with continuation spaces. Parsing unfolds then maps VEVENT properties. RRULE expansion honours INTERVAL/COUNT/UNTIL (MONTHLY clamps month-end days).

## Usage

```python
from doc_ical_builder import build_calendar

ics = build_calendar(events)
print(ics[:100])
```

CLI commands: `build EVENTS.json [--output FILE]` and `inspect FILE.ics [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).

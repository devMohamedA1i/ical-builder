import json
from datetime import UTC, datetime

from doc_ical_builder import build_calendar, expand_rrule, parse_calendar
from doc_ical_builder.cli import main

EVENTS = [
    {
        "uid": "evt-1",
        "summary": "Planning, review; weekly",
        "start": "2026-01-05T09:00:00Z",
        "end": "2026-01-05T10:00:00Z",
        "dtstamp": datetime(2026, 1, 1, tzinfo=UTC),
        "description": "Bring notes",
        "rrule": "FREQ=WEEKLY;COUNT=3",
    }
]


def test_build_parse_expand():
    text = build_calendar(EVENTS)
    assert "\\," in text and "\\;" in text
    parsed = parse_calendar(text)
    assert parsed[0]["SUMMARY"] == "Planning, review; weekly"
    expanded = expand_rrule(parsed[0]["DTSTART"], parsed[0]["RRULE"])
    assert len(expanded) == 3
    assert expanded[1].day == 12


def test_cli(tmp_path, capsys):
    events = tmp_path / "events.json"
    events.write_text(json.dumps(EVENTS, default=str))
    ics = tmp_path / "cal.ics"
    assert main(["build", str(events), "-o", str(ics)]) == 0
    capsys.readouterr()
    assert main(["inspect", str(ics), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload[0]["_expanded"] and len(payload[0]["_expanded"]) == 3

"""RFC 5545 iCalendar generation, parsing, and RRULE expansion."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta


def escape_text(value):
    text = str(value).replace("\\", "\\\\")
    text = text.replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    return text


def fold_line(line, limit=75):
    raw = str(line).encode("utf-8")
    if len(raw) <= limit:
        return str(line)
    chunks = []
    current = b""
    for word in str(line).split(" "):
        piece = (word + " ").encode("utf-8")
        candidate = current + (b"" if not current else b"") + piece
        if len(candidate) > limit and current:
            chunks.append(current.rstrip())
            current = b" " + piece
        else:
            current = candidate
    if current:
        chunks.append(current)
    return "\r\n".join(c.decode("utf-8", errors="replace") for c in chunks)


def _format_dt(value):
    if isinstance(value, datetime):
        moment = value.astimezone(UTC) if value.tzinfo else value
        return moment.strftime("%Y%m%dT%H%M%SZ")
    if isinstance(value, date):
        return value.strftime("%Y%m%d")
    text = str(value)
    if "T" in text:
        return text.replace("-", "").replace(":", "").replace(".", "")
    return text.replace("-", "")


def build_calendar(events, prodid="-//doc-ical-builder//EN"):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", f"PRODID:{prodid}"]
    for event in events or []:
        lines.append("BEGIN:VEVENT")
        lines.append(f"UID:{event.get('uid', 'event-1')}")
        lines.append(f"DTSTAMP:{_format_dt(event.get('dtstamp', datetime.now(UTC)))}")
        lines.append(f"DTSTART:{_format_dt(event.get('start'))}")
        if event.get("end") is not None:
            lines.append(f"DTEND:{_format_dt(event['end'])}")
        lines.append(f"SUMMARY:{escape_text(event.get('summary', ''))}")
        if event.get("description"):
            lines.append(f"DESCRIPTION:{escape_text(event['description'])}")
        if event.get("location"):
            lines.append(f"LOCATION:{escape_text(event['location'])}")
        if event.get("rrule"):
            lines.append(f"RRULE:{event['rrule']}")
        lines.append("END:VEVENT")
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold_line(line) for line in lines) + "\r\n"


def unfold(text):
    lines = []
    for raw in str(text).replace("\r\n", "\n").split("\n"):
        if raw[:1] in {" ", "\t"} and lines:
            lines[-1] += raw[1:]
        elif raw:
            lines.append(raw)
    return lines


def _unfold_map(lines):
    events = []
    current = None
    for line in lines:
        if line == "BEGIN:VEVENT":
            current = {}
            continue
        if line == "END:VEVENT" and current is not None:
            events.append(current)
            current = None
            continue
        if current is None:
            continue
        key, _, value = line.partition(":")
        value = value.replace("\\n", "\n").replace("\\,", ",").replace("\\;", ";")
        current[key.strip().upper()] = value
    return events


def parse_calendar(text):
    return _unfold_map(unfold(text))


def _parse_dt(value):
    text = str(value).strip()
    if "T" in text:
        fmt = "%Y%m%dT%H%M%SZ" if text.endswith("Z") else "%Y%m%dT%H%M%S"
        return datetime.strptime(text, fmt).replace(tzinfo=UTC)
    return datetime.strptime(text, "%Y%m%d").replace(tzinfo=UTC)


def expand_rrule(dtstart, rrule):
    params = {}
    for piece in str(rrule).split(";"):
        key, _, value = piece.partition("=")
        params[key.upper()] = value
    freq = params.get("FREQ", "DAILY").upper()
    interval = int(params.get("INTERVAL", 1))
    count = int(params["COUNT"]) if "COUNT" in params else 10
    until = _parse_dt(params["UNTIL"]) if "UNTIL" in params else None
    start = dtstart if isinstance(dtstart, datetime) else _parse_dt(dtstart)
    out = []
    current = start
    step_days = {"DAILY": interval, "WEEKLY": 7 * interval}.get(freq)
    for _ in range(count):
        if until and current > until:
            break
        out.append(current)
        if freq == "MONTHLY":
            month_index = current.month - 1 + interval
            year = current.year + month_index // 12
            month = month_index % 12 + 1
            day = min(
                current.day,
                [31, 29 if year % 4 == 0 else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][
                    month - 1
                ],
            )
            current = current.replace(year=year, month=month, day=day)
        elif step_days:
            current = current + timedelta(days=step_days)
        else:
            raise ValueError(f"unsupported RRULE FREQ: {freq}")
    return out

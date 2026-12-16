"""iCalendar building and RRULE expansion."""

from .core import build_calendar, expand_rrule, fold_line, parse_calendar, unfold

__version__ = "0.1.0"
__all__ = ["build_calendar", "expand_rrule", "fold_line", "parse_calendar", "unfold"]

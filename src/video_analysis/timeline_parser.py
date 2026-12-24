"""Parsing helpers for native video timeline responses."""

import math
import re


_TIMESTAMP = r"(?:\d+:\d{2}(?:\.\d+)?|\d+(?:\.\d+)?s?)"
_TIMELINE_LINE = re.compile(
    rf"^\s*(?:\[(?P<bracketed>{_TIMESTAMP})\]|(?P<plain>{_TIMESTAMP}))\s*:\s*(?P<description>\S(?:.*\S)?)\s*$"
)


def parse_timeline_line(line):
    """Return a native timeline entry, or None when *line* is not valid data."""
    match = _TIMELINE_LINE.fullmatch(line)
    if match is None:
        return None

    timestamp_text = match.group("bracketed") or match.group("plain")
    try:
        if ":" in timestamp_text:
            minutes, seconds = timestamp_text.split(":", 1)
            seconds_value = float(seconds)
            if seconds_value >= 60:
                return None
            timestamp = int(minutes) * 60 + seconds_value
        else:
            timestamp = float(timestamp_text.removesuffix("s"))
    except (ValueError, OverflowError):
        return None

    if not math.isfinite(timestamp):
        return None
    return {
        "timestamp": timestamp,
        "description": f"[NATIVE] {match.group('description')}",
    }

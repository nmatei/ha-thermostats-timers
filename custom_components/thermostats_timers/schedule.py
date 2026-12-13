"""Calendar logic: which events concern a device, and when.

Pure: no Home Assistant imports, so it is tested without one.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta
import unicodedata


@dataclass(frozen=True)
class Event:
    """A calendar event with a start and end time (never all-day)."""

    start: datetime
    end: datetime
    summary: str = ""
    location: str = ""
    description: str = ""


def normalize(text: str | None) -> str:
    """Lower case without diacritics, so "Albinuțe" matches "albinute"."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    return "".join(c for c in decomposed if not unicodedata.combining(c)).casefold()


def parse_keywords(raw: str | Iterable[str] | None) -> tuple[str, ...]:
    """Keywords as typed in the form: separated by commas or new lines."""
    if raw is None:
        return ()
    parts = raw.replace("\n", ",").split(",") if isinstance(raw, str) else raw
    keywords = (normalize(part).strip() for part in parts)
    return tuple(dict.fromkeys(k for k in keywords if k))


def matches(event: Event, keywords: Iterable[str]) -> bool:
    """True if a keyword appears in the title, location or description."""
    fields = [
        normalize(event.summary),
        normalize(event.location),
        normalize(event.description),
    ]
    return any(keyword in field for keyword in keywords for field in fields)


def in_months(months: Iterable[int] | None, month: int) -> bool:
    """No months chosen means all year."""
    chosen = set(months or ())
    return not chosen or month in chosen


def parse_months(text: str | None) -> list[int]:
    """Months as typed on the device page: "10-4, 6". Empty means all year.

    A range may run over the end of the year. Raises ValueError otherwise.
    """
    months: list[int] = []
    for part in (text or "").replace(";", ",").split(","):
        if not part.strip():
            continue
        first, dash, last = part.partition("-")
        start, end = int(first), int(last) if dash else int(first)
        if not (1 <= start <= 12 and 1 <= end <= 12):
            raise ValueError(part.strip())
        month = start
        while True:
            if month not in months:
                months.append(month)
            if month == end:
                break
            month = month % 12 + 1
    return months


def format_months(months: Iterable[int] | None) -> str:
    """The shortest text `parse_months` reads back: [10, 11, 12, 1] is "10-1"."""
    chosen = set(months or ())
    if len(chosen) == 12:
        return ""
    parts = []
    for start in sorted(chosen):
        if (start - 2) % 12 + 1 in chosen:
            continue
        end = start
        while end % 12 + 1 in chosen:
            end = end % 12 + 1
        parts.append(str(start) if end == start else f"{start}-{end}")
    return ", ".join(parts)


def current_event(
    events: Iterable[Event], keywords: Iterable[str], lead: timedelta, now: datetime
) -> Event | None:
    """The matching event to show for the device now, if it should be warm.

    A device starts `lead` before an event and stays on while any event
    counts. An event in progress is shown before one yet to start; of several
    alike, the one ending last.
    """
    keywords = tuple(keywords)
    running = [
        event
        for event in events
        if event.start - lead <= now < event.end and matches(event, keywords)
    ]
    return max(
        running, key=lambda event: (event.start <= now, event.end), default=None
    )


def next_change(
    events: Iterable[Event], keywords: Iterable[str], lead: timedelta, now: datetime
) -> datetime | None:
    """The next moment after `now` when a matching event starts or stops counting."""
    keywords = tuple(keywords)
    moments = [
        moment
        for event in events
        if matches(event, keywords)
        for moment in (event.start - lead, event.end)
        if moment > now
    ]
    return min(moments, default=None)

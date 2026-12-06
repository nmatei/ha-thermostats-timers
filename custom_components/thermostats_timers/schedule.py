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


def current_event(
    events: Iterable[Event], keywords: Iterable[str], lead: timedelta, now: datetime
) -> Event | None:
    """The matching event the device should be warm for now.

    A device starts `lead` before the event and stops when it ends. With
    several at once, the one ending last decides when the device stops.
    """
    keywords = tuple(keywords)
    running = [
        event
        for event in events
        if event.start - lead <= now < event.end and matches(event, keywords)
    ]
    return max(running, key=lambda event: event.end, default=None)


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

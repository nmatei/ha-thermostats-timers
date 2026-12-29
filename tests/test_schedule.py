"""Calendar matching and windows, without Home Assistant."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from custom_components.thermostats_timers.schedule import (
    Event,
    current_event,
    format_months,
    in_months,
    matches,
    next_change,
    parse_keywords,
    parse_months,
)

NOON = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
TWO_HOURS = timedelta(hours=2)


def event(start_hour: float, end_hour: float, **fields: str) -> Event:
    day = NOON.replace(hour=0)
    return Event(
        day + timedelta(hours=start_hour), day + timedelta(hours=end_hour), **fields
    )


def test_keywords_are_split_on_commas_and_lose_case_and_diacritics():
    assert parse_keywords(" Sala Mare, bucătărie ,,\nAlbinuțe") == (
        "sala mare",
        "bucatarie",
        "albinute",
    )


def test_no_keywords_typed_means_none():
    assert parse_keywords(None) == ()
    assert parse_keywords("  ") == ()


def test_keyword_matches_title_location_or_description():
    keywords = parse_keywords("albinute")
    assert matches(event(18, 20, location="Albinuțe, Sala Mare"), keywords)
    assert matches(event(18, 20, summary="Grupa ALBINUTE"), keywords)
    assert matches(event(18, 20, description="la albinuţe"), keywords)
    assert not matches(
        event(18, 20, summary="Repetiții", location="Sanctuar"), keywords
    )


def test_event_counts_from_the_lead_time_before_it_until_it_ends():
    events = [event(15, 17, location="Albinute")]
    keywords = ("albinute",)
    at = lambda hour: NOON.replace(hour=0) + timedelta(hours=hour)
    assert current_event(events, keywords, TWO_HOURS, at(12.9)) is None
    assert current_event(events, keywords, TWO_HOURS, at(13)) is events[0]
    assert current_event(events, keywords, TWO_HOURS, at(16.9)) is events[0]
    assert current_event(events, keywords, TWO_HOURS, at(17)) is None


def test_of_overlapping_events_the_one_ending_last_decides():
    events = [event(11, 13, summary="albinute"), event(11.5, 15, summary="albinute")]
    assert current_event(events, ("albinute",), TWO_HOURS, NOON) is events[1]


def test_event_in_progress_is_shown_before_the_one_that_follows():
    events = [event(10, 12.5, summary="albinute"), event(13, 15, summary="albinute")]
    at = lambda hour: NOON.replace(hour=0) + timedelta(hours=hour)
    assert current_event(events, ("albinute",), TWO_HOURS, at(12)) is events[0]
    assert current_event(events, ("albinute",), TWO_HOURS, at(12.5)) is events[1]


def test_next_change_is_the_nearest_start_or_end_of_a_matching_event():
    events = [
        event(13, 14, summary="sanctuar"),
        event(15, 17, summary="albinute"),
    ]
    keywords = ("albinute",)
    assert next_change(events, keywords, TWO_HOURS, NOON) == NOON + timedelta(hours=1)
    assert next_change(
        events, keywords, TWO_HOURS, NOON + TWO_HOURS
    ) == NOON + timedelta(hours=5)
    assert next_change(events, keywords, TWO_HOURS, NOON + timedelta(hours=6)) is None


def test_no_months_chosen_means_all_year():
    assert in_months([], 7)
    assert in_months(None, 7)
    assert in_months([10, 11, 12, 1, 2, 3, 4], 12)
    assert not in_months([10, 11, 12, 1, 2, 3, 4], 7)


def test_months_are_read_as_numbers_and_ranges():
    assert parse_months("10-4") == [10, 11, 12, 1, 2, 3, 4]
    assert parse_months("3, 6-8") == [3, 6, 7, 8]
    assert parse_months(" 5 ; 5 - 5 ") == [5]
    assert parse_months("") == []
    assert parse_months(None) == []


@pytest.mark.parametrize("text", ["13", "0", "oct", "1-", "1-2-3", "4-13"])
def test_months_that_are_not_months_are_refused(text):
    with pytest.raises(ValueError):
        parse_months(text)


def test_months_are_written_as_the_shortest_ranges():
    assert format_months([10, 11, 12, 1, 2, 3, 4]) == "10-4"
    assert format_months([6, 10, 11, 12, 1]) == "6, 10-1"
    assert format_months([3]) == "3"
    assert format_months([]) == ""
    assert format_months(range(1, 13)) == ""
    for text in ("10-4", "6, 10-1", "1-3, 5, 7-9"):
        assert format_months(parse_months(text)) == text

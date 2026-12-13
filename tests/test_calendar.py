"""Calendar events: devices start ahead of them and return when they end."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

from .conftest import AC, AC_DEVICE, SALUS, SALUS_DEVICE, Climates, setup_entry
from .test_timers import (
    BACK_SALUS,
    COMFORT_SALUS,
    SALUS_TIMER,
    advance,
    cancel_timer,
    start_timer,
)

START = datetime(2026, 12, 6, 12, 0, tzinfo=dt_util.UTC)


@pytest.fixture(autouse=True)
def at_noon(freezer):
    freezer.move_to(START)


def hours(value: float) -> datetime:
    return START + timedelta(hours=value)


async def test_device_starts_its_lead_time_before_the_event_and_returns_at_its_end(
    hass: HomeAssistant, climates: Climates, freezer
):
    # 15:00 - 17:00; the thermostat starts two hours ahead.
    climates.add_event(hours(3), hours(5), summary="Grupa", location="Albinuțe")
    await setup_entry(hass, [SALUS_DEVICE])
    assert hass.states.get(SALUS_TIMER).state == "idle"
    assert climates.log == []

    await advance(hass, freezer, minutes=59)
    assert climates.log == []
    await advance(hass, freezer, minutes=1, seconds=1)
    assert climates.for_entity(SALUS) == COMFORT_SALUS
    state = hass.states.get(SALUS_TIMER)
    assert state.state == "calendar"
    assert state.attributes["event_summary"] == "Grupa"
    assert dt_util.parse_datetime(state.attributes["calendar_starts_at"]) == hours(3)
    assert dt_util.parse_datetime(state.attributes["calendar_ends_at"]) == hours(5)

    climates.clear()
    await advance(hass, freezer, hours=3, minutes=59)
    assert climates.log == []
    await advance(hass, freezer, minutes=1)
    assert climates.for_entity(SALUS) == BACK_SALUS
    assert hass.states.get(SALUS_TIMER).state == "idle"


async def test_device_stays_on_between_two_events_and_shows_the_one_in_progress(
    hass: HomeAssistant, climates: Climates, freezer
):
    # 12:00 - 13:00, then 13:30 - 15:00, which is already in its lead time.
    climates.add_event(hours(0), hours(1), summary="Prima", location="Albinuțe")
    climates.add_event(hours(1.5), hours(3), summary="A doua", location="Albinuțe")
    await setup_entry(hass, [SALUS_DEVICE])
    assert climates.for_entity(SALUS) == COMFORT_SALUS
    state = hass.states.get(SALUS_TIMER)
    assert state.attributes["event_summary"] == "Prima"
    assert dt_util.parse_datetime(state.attributes["calendar_starts_at"]) == hours(0)
    assert dt_util.parse_datetime(state.attributes["calendar_ends_at"]) == hours(1)

    climates.clear()
    await advance(hass, freezer, hours=1, seconds=1)
    assert climates.log == []
    state = hass.states.get(SALUS_TIMER)
    assert state.state == "calendar"
    assert state.attributes["event_summary"] == "A doua"
    assert dt_util.parse_datetime(state.attributes["calendar_starts_at"]) == hours(1.5)
    assert dt_util.parse_datetime(state.attributes["calendar_ends_at"]) == hours(3)

    await advance(hass, freezer, hours=2)
    assert climates.for_entity(SALUS) == BACK_SALUS
    assert hass.states.get(SALUS_TIMER).state == "idle"


async def test_each_device_follows_only_events_with_its_keywords(
    hass: HomeAssistant, climates: Climates
):
    climates.add_event(hours(0), hours(2), summary="Masa", description="Bucătărie")
    await setup_entry(hass, [SALUS_DEVICE, AC_DEVICE])
    assert climates.for_entity(SALUS) == []
    assert climates.for_entity(AC) == [
        ("turn_on", {}),
        ("set_temperature", {"temperature": 21.0, "hvac_mode": "cool"}),
    ]


async def test_event_added_later_is_picked_up(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [SALUS_DEVICE])
    climates.add_event(hours(1), hours(2), location="albinute")
    await advance(hass, freezer, minutes=5, seconds=1)
    assert climates.for_entity(SALUS) == COMFORT_SALUS


async def test_all_day_events_are_ignored(hass: HomeAssistant, climates: Climates):
    climates.events.append(
        {"start": "2026-12-06", "end": "2026-12-07", "summary": "albinute"}
    )
    await setup_entry(hass, [SALUS_DEVICE])
    assert climates.log == []


async def test_events_outside_the_chosen_months_do_not_start_the_device(
    hass: HomeAssistant, climates: Climates
):
    climates.add_event(hours(0), hours(2), location="albinute")
    winter = ["10", "11", "12", "1", "2", "3", "4"]
    await setup_entry(hass, [{**SALUS_DEVICE, "months": ["5", "6", "7", "8", "9"]}])
    assert climates.log == []

    entry = await setup_entry(
        hass, [{**SALUS_DEVICE, "climate_entity": AC, "months": winter}]
    )
    assert entry and climates.for_entity(AC) != []


async def test_calendar_switch_off_makes_the_device_ignore_events(
    hass: HomeAssistant, climates: Climates
):
    climates.add_event(hours(0), hours(2), location="albinute")
    await setup_entry(hass, [SALUS_DEVICE])
    switch = "switch.albinute_start_for_calendar_events"
    assert hass.states.get(switch).state == "on"
    climates.clear()

    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": switch}, blocking=True
    )
    await hass.async_block_till_done()
    assert climates.for_entity(SALUS) == BACK_SALUS
    assert hass.states.get(SALUS_TIMER).state == "idle"

    # Timers still work.
    climates.clear()
    await start_timer(hass, SALUS_TIMER, 30)
    assert climates.for_entity(SALUS) == COMFORT_SALUS


async def test_timer_ending_during_an_event_leaves_the_device_on(
    hass: HomeAssistant, climates: Climates, freezer
):
    climates.add_event(hours(0), hours(2), location="albinute")
    await setup_entry(hass, [SALUS_DEVICE])
    await start_timer(hass, SALUS_TIMER, 30)
    assert hass.states.get(SALUS_TIMER).state == "timer_and_calendar"
    climates.clear()

    await advance(hass, freezer, minutes=30, seconds=1)
    assert climates.log == []
    assert hass.states.get(SALUS_TIMER).state == "calendar"

    await advance(hass, freezer, minutes=90)
    assert climates.for_entity(SALUS) == BACK_SALUS


async def test_event_ending_during_a_timer_leaves_the_device_on(
    hass: HomeAssistant, climates: Climates, freezer
):
    climates.add_event(hours(0), hours(1), location="albinute")
    await setup_entry(hass, [SALUS_DEVICE])
    await start_timer(hass, SALUS_TIMER, 120)
    climates.clear()

    await advance(hass, freezer, minutes=60, seconds=1)
    assert climates.log == []
    assert hass.states.get(SALUS_TIMER).state == "timer"

    await cancel_timer(hass, SALUS_TIMER)
    assert climates.for_entity(SALUS) == BACK_SALUS


async def test_device_on_for_an_event_stays_on_through_a_restart_with_no_calendar_yet(
    hass: HomeAssistant, climates: Climates, freezer
):
    climates.add_event(hours(0), hours(2), location="albinute")
    entry = await setup_entry(hass, [SALUS_DEVICE])
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    climates.clear()

    # The calendar does not answer while Home Assistant starts.
    climates.calendar_broken = True
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert climates.log == []

    # Once it answers the event is over: only now the device returns.
    climates.calendar_broken = False
    climates.events.clear()
    await advance(hass, freezer, minutes=5, seconds=1)
    assert climates.for_entity(SALUS) == BACK_SALUS


async def test_event_that_ended_while_down_returns_the_device_at_startup(
    hass: HomeAssistant, climates: Climates, freezer
):
    climates.add_event(hours(0), hours(2), location="albinute")
    entry = await setup_entry(hass, [SALUS_DEVICE])
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()
    climates.clear()

    freezer.tick(timedelta(hours=3))
    climates.events.clear()
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert climates.for_entity(SALUS) == BACK_SALUS


KEYWORDS = "text.albinute_calendar_keywords"
MONTHS = "text.albinute_months_with_calendar_start"
LEAD_TIME = "number.albinute_start_before_the_event"


async def set_value(hass: HomeAssistant, entity_id: str, value) -> None:
    await hass.services.async_call(
        entity_id.split(".")[0],
        "set_value",
        {"entity_id": entity_id, "value": value},
        blocking=True,
    )
    await hass.async_block_till_done()


async def test_keywords_changed_on_the_device_page_count_at_once(
    hass: HomeAssistant, climates: Climates
):
    climates.add_event(hours(1), hours(3), summary="Repetiții cor")
    entry = await setup_entry(hass, [SALUS_DEVICE])
    assert climates.log == []

    await set_value(hass, KEYWORDS, "albinute, cor")
    assert climates.for_entity(SALUS) == COMFORT_SALUS
    assert hass.states.get(SALUS_TIMER).state == "calendar"
    assert hass.states.get(KEYWORDS).state == "albinute, cor"
    (subentry,) = entry.subentries.values()
    assert subentry.data["keywords"] == "albinute, cor"

    climates.clear()
    await set_value(hass, KEYWORDS, "")
    assert climates.for_entity(SALUS) == BACK_SALUS
    (subentry,) = entry.subentries.values()
    assert "keywords" not in subentry.data


async def test_lead_time_changed_on_the_device_page_counts_at_once(
    hass: HomeAssistant, climates: Climates
):
    # Starts in 2 h 30 min; the device is set to start 2 h ahead.
    climates.add_event(hours(2.5), hours(4), summary="Albinute")
    entry = await setup_entry(hass, [SALUS_DEVICE])
    assert hass.states.get(LEAD_TIME).state == "120.0"
    assert climates.log == []

    await set_value(hass, LEAD_TIME, 150)
    assert climates.for_entity(SALUS) == COMFORT_SALUS
    (subentry,) = entry.subentries.values()
    assert subentry.data["lead_time"] == {"hours": 2, "minutes": 30, "seconds": 0}


async def test_a_longer_lead_time_reads_the_calendar_further_ahead(
    hass: HomeAssistant, climates: Climates
):
    await setup_entry(hass, [AC_DEVICE])
    # Added after the calendar was read.
    climates.add_event(hours(5), hours(6), summary="Sala mare")
    await set_value(hass, "number.ac_kitchen_start_before_the_event", 6 * 60)
    assert hass.states.get("sensor.ac_kitchen_timer").state == "calendar"


async def test_months_changed_on_the_device_page_count_at_once(
    hass: HomeAssistant, climates: Climates
):
    climates.add_event(hours(1), hours(3), summary="Albinute")
    entry = await setup_entry(hass, [SALUS_DEVICE])
    assert hass.states.get(MONTHS).state == ""
    assert climates.for_entity(SALUS) == COMFORT_SALUS

    # It is December.
    climates.clear()
    await set_value(hass, MONTHS, "4-10")
    assert climates.for_entity(SALUS) == BACK_SALUS
    (subentry,) = entry.subentries.values()
    assert subentry.data["months"] == ["4", "5", "6", "7", "8", "9", "10"]

    climates.clear()
    await set_value(hass, MONTHS, "10 - 4")
    assert climates.for_entity(SALUS) == COMFORT_SALUS
    assert hass.states.get(MONTHS).state == "10-4"


async def test_months_that_cannot_be_read_are_refused(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [{**SALUS_DEVICE, "months": ["10", "11"]}])
    for wrong in ("13", "oct", "0-4"):
        with pytest.raises(ServiceValidationError):
            await set_value(hass, MONTHS, wrong)
    (subentry,) = entry.subentries.values()
    assert subentry.data["months"] == ["10", "11"]


async def test_icon_changed_on_the_device_page_reaches_the_card(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE])
    assert hass.states.get(SALUS_TIMER).attributes["device_icon"] is None

    await set_value(hass, "text.albinute_icon", "mdi:bee")
    assert hass.states.get(SALUS_TIMER).attributes["device_icon"] == "mdi:bee"
    assert hass.states.get("text.albinute_icon").attributes["icon"] == "mdi:bee"
    (subentry,) = entry.subentries.values()
    assert subentry.data["icon"] == "mdi:bee"
    # Changing the icon drives nothing.
    assert climates.log == []

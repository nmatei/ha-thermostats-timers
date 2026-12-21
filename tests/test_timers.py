"""Timers: comfort settings while one runs, back when it ends."""

from __future__ import annotations

from datetime import timedelta

import pytest
from pytest_homeassistant_custom_component.common import async_fire_time_changed

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.util import dt as dt_util

from .conftest import AC, AC_DEVICE, SALUS, SALUS_DEVICE, Climates, setup_entry

SALUS_TIMER = "sensor.albinute_timer"
AC_TIMER = "sensor.ac_kitchen_timer"

COMFORT_SALUS = [
    ("set_preset_mode", {"preset_mode": "Permanent Hold"}),
    ("set_temperature", {"temperature": 21.0}),
]
BACK_SALUS = [("set_preset_mode", {"preset_mode": "Follow Schedule"})]


async def start_timer(hass: HomeAssistant, entity_id: str, minutes: float) -> None:
    await hass.services.async_call(
        "thermostats_timers",
        "start_timer",
        {"entity_id": entity_id, "minutes": minutes},
        blocking=True,
    )
    await hass.async_block_till_done()


async def cancel_timer(hass: HomeAssistant, entity_id: str) -> None:
    await hass.services.async_call(
        "thermostats_timers", "cancel_timer", {"entity_id": entity_id}, blocking=True
    )
    await hass.async_block_till_done()


async def advance(hass: HomeAssistant, freezer, **delta: float) -> None:
    freezer.tick(timedelta(**delta))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()


async def test_timer_holds_a_thermostat_on_its_preset_and_returns_it(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    assert hass.states.get(SALUS_TIMER).state == "idle"
    assert climates.log == []

    await start_timer(hass, SALUS_TIMER, 60)
    assert climates.for_entity(SALUS) == COMFORT_SALUS
    state = hass.states.get(SALUS_TIMER)
    assert state.state == "timer"
    assert state.attributes["timer_minutes"] == 60
    assert dt_util.parse_datetime(
        state.attributes["timer_ends_at"]
    ) == dt_util.utcnow() + timedelta(minutes=60)
    assert state.attributes["climate_entity"] == SALUS

    climates.clear()
    await advance(hass, freezer, minutes=59)
    assert climates.log == []
    await advance(hass, freezer, minutes=1, seconds=1)
    assert climates.for_entity(SALUS) == BACK_SALUS
    state = hass.states.get(SALUS_TIMER)
    assert state.state == "idle"
    assert state.attributes["timer_ends_at"] is None


async def test_timer_turns_an_air_conditioner_on_in_its_mode_and_off_again(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [AC_DEVICE], calendar=None)
    await start_timer(hass, AC_TIMER, 30)
    assert climates.for_entity(AC) == [
        ("turn_on", {}),
        ("set_temperature", {"temperature": 21.0, "hvac_mode": "cool"}),
    ]
    climates.clear()
    await advance(hass, freezer, minutes=30, seconds=1)
    assert climates.for_entity(AC) == [("turn_off", {})]


async def test_new_timer_replaces_the_running_one(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 240)
    await advance(hass, freezer, minutes=10)
    climates.clear()
    await start_timer(hass, SALUS_TIMER, 30)
    # Already at the comfort settings: nothing is sent again.
    assert climates.log == []
    assert hass.states.get(SALUS_TIMER).attributes["timer_minutes"] == 30
    await advance(hass, freezer, minutes=30, seconds=1)
    assert climates.for_entity(SALUS) == BACK_SALUS


async def test_cancelled_timer_returns_the_device_at_once(
    hass: HomeAssistant, climates: Climates
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    climates.clear()
    await cancel_timer(hass, SALUS_TIMER)
    assert climates.for_entity(SALUS) == BACK_SALUS
    assert hass.states.get(SALUS_TIMER).state == "idle"


async def test_timers_of_two_devices_do_not_touch_each_other(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [SALUS_DEVICE, AC_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    await start_timer(hass, AC_TIMER, 30)
    climates.clear()
    await advance(hass, freezer, minutes=30, seconds=1)
    assert climates.for_entity(AC) == [("turn_off", {})]
    assert climates.for_entity(SALUS) == []
    assert hass.states.get(SALUS_TIMER).state == "timer"


async def test_timer_survives_a_restart(
    hass: HomeAssistant, climates: Climates, freezer
):
    entry = await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    ends_at = hass.states.get(SALUS_TIMER).attributes["timer_ends_at"]

    await advance(hass, freezer, minutes=20)
    climates.clear()
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    state = hass.states.get(SALUS_TIMER)
    assert state.state == "timer"
    assert state.attributes["timer_ends_at"] == ends_at
    assert climates.log == []

    await advance(hass, freezer, minutes=40, seconds=1)
    assert climates.for_entity(SALUS) == BACK_SALUS


async def test_timer_that_ran_out_while_down_returns_the_device_at_startup(
    hass: HomeAssistant, climates: Climates, freezer
):
    entry = await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    assert await hass.config_entries.async_unload(entry.entry_id)
    await hass.async_block_till_done()

    freezer.tick(timedelta(hours=3))
    climates.clear()
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()

    assert climates.for_entity(SALUS) == BACK_SALUS
    assert hass.states.get(SALUS_TIMER).state == "idle"


async def test_device_that_was_unreachable_gets_its_settings_once_it_answers(
    hass: HomeAssistant, climates: Climates
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    climates.set_unavailable(SALUS)
    await start_timer(hass, SALUS_TIMER, 60)
    assert climates.log == []
    assert hass.states.get(SALUS_TIMER).attributes["last_error"] == "unavailable"

    climates.set_available(SALUS)
    await hass.async_block_till_done()
    assert climates.for_entity(SALUS) == COMFORT_SALUS
    assert hass.states.get(SALUS_TIMER).attributes["last_error"] is None


async def test_device_unreachable_when_the_timer_ends_is_returned_later(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    climates.clear()
    climates.set_unavailable(SALUS)
    await advance(hass, freezer, minutes=60, seconds=1)
    assert climates.log == []

    climates.set_available(SALUS)
    await hass.async_block_till_done()
    assert climates.for_entity(SALUS) == BACK_SALUS


async def test_setting_changed_by_hand_during_a_timer_is_corrected(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 240)
    climates.clear()
    old = hass.states.get(SALUS)
    hass.states.async_set(
        SALUS, old.state, {**old.attributes, "preset_mode": "Follow Schedule"}
    )
    await advance(hass, freezer, minutes=15, seconds=1)
    assert climates.for_entity(SALUS) == COMFORT_SALUS


async def test_device_with_its_own_check_interval_is_corrected_that_often(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(
        hass, [{**SALUS_DEVICE, "reconcile_minutes": 1}, AC_DEVICE], calendar=None
    )
    await start_timer(hass, SALUS_TIMER, 240)
    await start_timer(hass, AC_TIMER, 240)
    climates.clear()
    old = hass.states.get(SALUS)
    hass.states.async_set(
        SALUS, old.state, {**old.attributes, "preset_mode": "Follow Schedule"}
    )
    hass.states.async_set(AC, "off", hass.states.get(AC).attributes)
    await advance(hass, freezer, minutes=1, seconds=1)
    assert climates.for_entity(SALUS) == COMFORT_SALUS
    # The other device keeps the default 15 minutes.
    assert climates.for_entity(AC) == []

    await advance(hass, freezer, minutes=14)
    assert climates.for_entity(AC) != []


async def test_changing_the_comfort_temperature_applies_it_to_a_running_timer(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    number = "number.albinute_comfort_temperature"
    assert float(hass.states.get(number).state) == 21.0
    await start_timer(hass, SALUS_TIMER, 60)
    climates.clear()

    await hass.services.async_call(
        "number", "set_value", {"entity_id": number, "value": 22.5}, blocking=True
    )
    await hass.async_block_till_done()

    assert ("set_temperature", {"temperature": 22.5}) in climates.for_entity(SALUS)
    assert float(hass.states.get(number).state) == 22.5
    # Kept in the device's configuration, and the timer went on undisturbed.
    (subentry,) = entry.subentries.values()
    assert subentry.data["temperature"] == 22.5
    assert hass.states.get(SALUS_TIMER).state == "timer"


async def set_temperature(
    hass: HomeAssistant, entity_id: str, temperature: float, save: bool = False
) -> None:
    await hass.services.async_call(
        "thermostats_timers",
        "set_temperature",
        {"entity_id": entity_id, "temperature": temperature, "save": save},
        blocking=True,
    )
    await hass.async_block_till_done()


async def test_set_temperature_holds_the_device_at_the_chosen_temperature(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    climates.clear()

    await set_temperature(hass, SALUS_TIMER, 23.5)

    assert climates.for_entity(SALUS) == [
        COMFORT_SALUS[0],
        ("set_temperature", {"temperature": 23.5}),
    ]
    state = hass.states.get(SALUS_TIMER)
    assert state.attributes["temperature_override"] == 23.5
    # The comfort temperature stays as it was.
    assert state.attributes["temperature"] == 21.0
    (subentry,) = entry.subentries.values()
    assert subentry.data["temperature"] == 21.0


async def test_reconcile_keeps_the_chosen_temperature(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 240)
    await set_temperature(hass, SALUS_TIMER, 23.5)
    climates.clear()
    await advance(hass, freezer, minutes=15, seconds=1)
    assert climates.log == []


async def test_chosen_temperature_survives_a_new_timer(
    hass: HomeAssistant, climates: Climates
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    await set_temperature(hass, SALUS_TIMER, 23.5)
    climates.clear()
    await start_timer(hass, SALUS_TIMER, 120)
    assert climates.log == []
    assert hass.states.get(SALUS_TIMER).attributes["temperature_override"] == 23.5


async def test_chosen_temperature_is_dropped_when_the_device_returns(
    hass: HomeAssistant, climates: Climates, freezer
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    await set_temperature(hass, SALUS_TIMER, 23.5)

    # The end action fails: the chosen temperature is kept with `active`.
    climates.set_unavailable(SALUS)
    await advance(hass, freezer, minutes=60, seconds=1)
    assert hass.states.get(SALUS_TIMER).attributes["temperature_override"] == 23.5

    climates.set_available(SALUS)
    await hass.async_block_till_done()
    assert hass.states.get(SALUS_TIMER).attributes["temperature_override"] is None

    climates.clear()
    await start_timer(hass, SALUS_TIMER, 60)
    assert climates.for_entity(SALUS) == COMFORT_SALUS


async def test_saving_the_temperature_changes_the_comfort_temperature(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    await set_temperature(hass, SALUS_TIMER, 23.5)
    climates.clear()

    await set_temperature(hass, SALUS_TIMER, 22.0, save=True)

    assert climates.for_entity(SALUS) == [
        COMFORT_SALUS[0],
        ("set_temperature", {"temperature": 22.0}),
    ]
    state = hass.states.get(SALUS_TIMER)
    assert state.attributes["temperature"] == 22.0
    assert state.attributes["temperature_override"] is None
    (subentry,) = entry.subentries.values()
    assert subentry.data["temperature"] == 22.0


async def test_saving_the_temperature_of_an_idle_device_does_not_touch_it(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await set_temperature(hass, SALUS_TIMER, 22.0, save=True)
    assert climates.log == []
    (subentry,) = entry.subentries.values()
    assert subentry.data["temperature"] == 22.0


async def test_choosing_a_temperature_for_an_idle_device_is_refused(
    hass: HomeAssistant, climates: Climates
):
    await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    with pytest.raises(ServiceValidationError):
        await set_temperature(hass, SALUS_TIMER, 23.5)
    assert climates.log == []
    assert hass.states.get(SALUS_TIMER).attributes["temperature_override"] is None


async def test_chosen_temperature_survives_a_restart(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE], calendar=None)
    await start_timer(hass, SALUS_TIMER, 60)
    await set_temperature(hass, SALUS_TIMER, 23.5)
    climates.clear()
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert hass.states.get(SALUS_TIMER).attributes["temperature_override"] == 23.5
    assert climates.log == []

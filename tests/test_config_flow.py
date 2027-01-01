"""Config flow: the calendar, then one subentry per device."""

from __future__ import annotations

import pytest

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType, InvalidData

from custom_components.thermostats_timers.const import DOMAIN, SUBENTRY_DEVICE

from .conftest import (
    AC,
    AC_DEVICE,
    CALENDAR,
    SALUS,
    SALUS_DEVICE,
    Climates,
    setup_entry,
)

DEVICE_FORM = {
    "climate_entity": SALUS,
    "icon": "mdi:bee",
    "temperature": 21,
    "temperature_step": "0.5",
    "keywords": "albinute",
    "lead_time": {"hours": 2, "minutes": 0, "seconds": 0},
    "months": ["10", "11", "12", "1", "2", "3", "4"],
    "reconcile_minutes": 1,
}


async def start_adding(hass: HomeAssistant, entry, copy_from: str | None = None):
    """Open the add flow up to the device form."""
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_DEVICE), context={"source": SOURCE_USER}
    )
    if entry.subentries:
        # With devices already there, the flow first offers to copy one.
        assert result["type"] is FlowResultType.FORM and result["step_id"] == "user"
        result = await hass.config_entries.subentries.async_configure(
            result["flow_id"], {"copy_from": copy_from} if copy_from else {}
        )
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "device"
    return result


async def add_device(hass: HomeAssistant, entry, form: dict):
    result = await start_adding(hass, entry)
    return await hass.config_entries.subentries.async_configure(result["flow_id"], form)


def suggested(result) -> dict:
    """What a form comes filled in with."""
    return {
        str(key): key.description["suggested_value"]
        for key in result["data_schema"].schema
        if key.description and "suggested_value" in key.description
    }


async def test_entry_is_created_with_the_chosen_calendar(
    hass: HomeAssistant, climates: Climates
):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {"calendar": CALENDAR}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {"calendar": CALENDAR}


async def test_entry_can_be_created_without_a_calendar(
    hass: HomeAssistant, climates: Climates
):
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {}


async def test_adding_a_thermostat_offers_its_presets_and_creates_its_entities(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [])
    result = await add_device(hass, entry, DEVICE_FORM)
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "modes"
    fields = {str(key): value for key, value in result["data_schema"].schema.items()}
    assert fields["preset_mode"].config["options"] == [
        "Follow Schedule",
        "Permanent Hold",
        "Off",
    ]
    assert fields["end_action"].config["options"] == ["preset", "turn_off"]

    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            "preset_mode": "Permanent Hold",
            "end_action": "preset",
            "end_preset": "Follow Schedule",
        },
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Albinute"
    await hass.async_block_till_done()

    (subentry,) = entry.subentries.values()
    assert subentry.data == {
        **DEVICE_FORM,
        "preset_mode": "Permanent Hold",
        "end_action": "preset",
        "end_preset": "Follow Schedule",
    }
    # The entry reloaded with the new device.
    timer = hass.states.get("sensor.albinute_timer")
    assert timer.state == "idle"
    assert timer.attributes["device_icon"] == "mdi:bee"
    assert hass.states.get("number.albinute_comfort_temperature").state == "21.0"
    assert hass.states.get("switch.albinute_start_for_calendar_events") is not None
    # The calendar settings can be seen and changed on the device page.
    assert hass.states.get("text.albinute_calendar_keywords").state == "albinute"
    assert hass.states.get("number.albinute_start_before_the_event").state == "120.0"
    assert hass.states.get("text.albinute_months_with_calendar_start").state == "10-4"
    icon = hass.states.get("text.albinute_icon")
    assert icon.state == "mdi:bee" and icon.attributes["icon"] == "mdi:bee"


async def test_device_without_presets_can_only_be_turned_off(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [])
    result = await add_device(
        hass, entry, {"climate_entity": AC, "temperature": 22, "name": "Kitchen"}
    )
    fields = {str(key): value for key, value in result["data_schema"].schema.items()}
    assert "preset_mode" not in fields and "end_preset" not in fields
    assert fields["end_action"].config["options"] == ["turn_off"]
    assert fields["hvac_mode"].config["options"] == ["cool", "heat", "fan_only"]

    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"hvac_mode": "cool", "end_action": "turn_off"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Kitchen"
    assert result["data"] == {
        "climate_entity": AC,
        "temperature": 22,
        "temperature_step": "0.5",
        "hvac_mode": "cool",
        "end_action": "turn_off",
    }


async def test_returning_to_a_preset_needs_the_preset(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [])
    result = await add_device(hass, entry, DEVICE_FORM)
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"end_action": "preset"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"end_preset": "end_preset_required"}


async def test_same_climate_entity_cannot_be_added_twice(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE])
    result = await add_device(hass, entry, DEVICE_FORM)
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"climate_entity": "already_configured"}


async def test_reconfiguring_a_device_keeps_what_was_not_changed(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE])
    (subentry_id,) = entry.subentries
    result = await entry.start_subentry_reconfigure_flow(hass, subentry_id)
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "reconfigure"

    # Keywords cleared, lead time changed.
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            "climate_entity": SALUS,
            "name": "Bees",
            "temperature": 20,
            "lead_time": {"hours": 1, "minutes": 30, "seconds": 0},
        },
    )
    assert result["step_id"] == "modes"
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            "preset_mode": "Permanent Hold",
            "end_action": "preset",
            "end_preset": "Follow Schedule",
        },
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()

    subentry = entry.subentries[subentry_id]
    assert subentry.title == "Bees"
    assert subentry.data == {
        "climate_entity": SALUS,
        "temperature": 20,
        "temperature_step": "0.5",
        "lead_time": {"hours": 1, "minutes": 30, "seconds": 0},
        "preset_mode": "Permanent Hold",
        "end_action": "preset",
        "end_preset": "Follow Schedule",
    }


async def test_a_new_device_can_start_from_the_settings_of_another(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(
        hass, [{**SALUS_DEVICE, "months": ["10", "11"], "icon": "mdi:bee"}]
    )
    (subentry_id,) = entry.subentries
    result = await start_adding(hass, entry, copy_from=subentry_id)
    # Everything but the climate entity and the name is filled in.
    copied = {
        "icon": "mdi:bee",
        "temperature": 21.0,
        "temperature_step": "0.5",
        "keywords": "albinute",
        "lead_time": {"hours": 2, "minutes": 0, "seconds": 0},
        "months": ["10", "11"],
    }
    assert suggested(result) == copied

    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {**copied, "climate_entity": AC}
    )
    assert result["step_id"] == "modes"
    # The air conditioner has no presets: what was copied about them is dropped.
    assert suggested(result) == {"end_action": "turn_off"}
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"hvac_mode": "cool", "end_action": "turn_off"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "AC Kitchen"
    assert result["data"] == {
        **copied,
        "climate_entity": AC,
        "hvac_mode": "cool",
        "end_action": "turn_off",
    }


async def test_adding_without_copying_starts_from_the_defaults(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE])
    result = await start_adding(hass, entry)
    assert "keywords" not in suggested(result)
    assert suggested(result)["temperature"] == 21.0


async def test_reconfiguring_only_the_comfort_temperature_reaches_the_running_device(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [SALUS_DEVICE])
    controller = hass.data[DOMAIN][entry.entry_id]
    (subentry_id,) = entry.subentries
    result = await entry.start_subentry_reconfigure_flow(hass, subentry_id)
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            "climate_entity": SALUS,
            "temperature": 19,
            "keywords": "albinute, cor",
            "lead_time": {"hours": 2, "minutes": 0, "seconds": 0},
        },
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {
            "preset_mode": "Permanent Hold",
            "end_action": "preset",
            "end_preset": "Follow Schedule",
        },
    )
    assert result["type"] is FlowResultType.ABORT
    await hass.async_block_till_done()

    # Not reloaded, and the new values are in use.
    assert hass.data[DOMAIN][entry.entry_id] is controller
    assert hass.states.get("number.albinute_comfort_temperature").state == "19.0"
    assert hass.states.get("text.albinute_calendar_keywords").state == "albinute, cor"


async def test_the_temperature_step_is_chosen_per_device(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [AC_DEVICE])
    result = await add_device(
        hass, entry, {**DEVICE_FORM, "temperature": 20.6, "temperature_step": "0.1"}
    )
    fields = {str(key): value for key, value in result["data_schema"].schema.items()}
    assert "end_action" in fields
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"end_action": "turn_off"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()

    salus = hass.states.get("number.albinute_comfort_temperature")
    assert salus.attributes["step"] == 0.1
    assert (
        hass.states.get("sensor.albinute_timer").attributes["temperature_step"] == 0.1
    )
    # The other device keeps its own step.
    assert (
        hass.states.get("number.ac_kitchen_comfort_temperature").attributes["step"]
        == 0.5
    )
    assert (
        hass.states.get("sensor.ac_kitchen_timer").attributes["temperature_step"] == 0.5
    )


async def test_a_comfort_temperature_off_the_step_is_refused(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [])
    result = await add_device(
        hass, entry, {**DEVICE_FORM, "temperature": 20.7, "temperature_step": "0.5"}
    )
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "device"
    assert result["errors"] == {"temperature": "temperature_not_on_step"}

    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {**DEVICE_FORM, "temperature": 20.7, "temperature_step": "0.1"},
    )
    assert result["step_id"] == "modes"


async def test_a_step_the_unit_does_not_offer_is_refused(
    hass: HomeAssistant, climates: Climates
):
    entry = await setup_entry(hass, [])
    result = await start_adding(hass, entry)
    with pytest.raises(InvalidData):
        await hass.config_entries.subentries.async_configure(
            result["flow_id"], {**DEVICE_FORM, "temperature_step": "0.25"}
        )


async def test_a_device_added_before_the_step_existed_steps_by_half_a_degree(
    hass: HomeAssistant, climates: Climates
):
    old = {k: v for k, v in SALUS_DEVICE.items() if k != "temperature_step"}
    await setup_entry(hass, [old])
    assert (
        hass.states.get("number.albinute_comfort_temperature").attributes["step"] == 0.5
    )
    assert (
        hass.states.get("sensor.albinute_timer").attributes["temperature_step"] == 0.5
    )

"""Config flow: the calendar, then one subentry per device."""

from __future__ import annotations

from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType

from custom_components.thermostats_timers.const import DOMAIN, SUBENTRY_DEVICE

from .conftest import AC, CALENDAR, SALUS, SALUS_DEVICE, Climates, setup_entry

DEVICE_FORM = {
    "climate_entity": SALUS,
    "temperature": 21,
    "keywords": "albinute",
    "lead_time": {"hours": 2, "minutes": 0, "seconds": 0},
    "months": ["10", "11", "12", "1", "2", "3", "4"],
}


async def add_device(hass: HomeAssistant, entry, form: dict):
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_DEVICE), context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM and result["step_id"] == "user"
    return await hass.config_entries.subentries.async_configure(
        result["flow_id"], form
    )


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
    assert hass.states.get("sensor.albinute_timer").state == "idle"
    assert hass.states.get("number.albinute_comfort_temperature") is not None
    assert hass.states.get("switch.albinute_start_for_calendar_events") is not None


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
        "lead_time": {"hours": 1, "minutes": 30, "seconds": 0},
        "preset_mode": "Permanent Hold",
        "end_action": "preset",
        "end_preset": "Follow Schedule",
    }

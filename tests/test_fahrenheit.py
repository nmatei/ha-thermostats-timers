"""On a Home Assistant that uses Fahrenheit every temperature is in Fahrenheit."""

from __future__ import annotations

import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
)
import voluptuous as vol

from homeassistant.components.climate import (
    ClimateEntity,
    ClimateEntityFeature,
    HVACMode,
)
from homeassistant.const import ATTR_TEMPERATURE, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType, InvalidData
from homeassistant.setup import async_setup_component
from homeassistant.util.unit_system import US_CUSTOMARY_SYSTEM

from custom_components.thermostats_timers.const import DOMAIN, SUBENTRY_DEVICE

from .conftest import AC_DEVICE, SALUS, SALUS_DEVICE, Climates, setup_entry

SALUS_TIMER = "sensor.albinute_timer"
NUMBER = "number.albinute_comfort_temperature"
SALUS_70 = {**SALUS_DEVICE, "temperature": 70.0, "temperature_step": "1"}


@pytest.fixture
def fahrenheit(hass: HomeAssistant) -> None:
    hass.config.units = US_CUSTOMARY_SYSTEM


async def act(hass: HomeAssistant, action: str, **data) -> None:
    await hass.services.async_call(
        DOMAIN, action, {"entity_id": SALUS_TIMER, **data}, blocking=True
    )
    await hass.async_block_till_done()


class CelsiusAirConditioner(ClimateEntity):
    """Works in Celsius inside; Home Assistant converts, and checks the range."""

    _attr_should_poll = False
    _attr_temperature_unit = UnitOfTemperature.CELSIUS
    _attr_min_temp = 16
    _attr_max_temp = 30
    _attr_target_temperature = 25.0
    _attr_hvac_mode = HVACMode.OFF
    _attr_hvac_modes = [HVACMode.OFF, HVACMode.COOL]
    _attr_supported_features = (
        ClimateEntityFeature.TARGET_TEMPERATURE
        | ClimateEntityFeature.TURN_ON
        | ClimateEntityFeature.TURN_OFF
    )

    async def async_turn_on(self) -> None:
        self._attr_hvac_mode = HVACMode.COOL
        self.async_write_ha_state()

    async def async_turn_off(self) -> None:
        self._attr_hvac_mode = HVACMode.OFF
        self.async_write_ha_state()

    async def async_set_temperature(self, **kwargs) -> None:
        self._attr_target_temperature = kwargs[ATTR_TEMPERATURE]
        self._attr_hvac_mode = kwargs.get("hvac_mode", self._attr_hvac_mode)
        self.async_write_ha_state()


async def add_from_the_form(
    hass: HomeAssistant, climate_entity: str
) -> MockConfigEntry:
    """Add a device leaving the comfort temperature the form suggests."""
    entry = MockConfigEntry(domain=DOMAIN, title="Thermostats Timers", data={})
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_DEVICE), context={"source": "user"}
    )
    suggested = {
        str(key): (key.description or {}).get("suggested_value")
        for key in result["data_schema"].schema
    }
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"],
        {"climate_entity": climate_entity, "temperature": suggested["temperature"]},
    )
    result = await hass.config_entries.subentries.async_configure(
        result["flow_id"], {"end_action": "turn_off", "hvac_mode": "cool"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    return entry


async def test_a_real_climate_entity_reaches_the_comfort_temperature(
    hass: HomeAssistant, fahrenheit: None
) -> None:
    assert await async_setup_component(hass, "climate", {})
    air_conditioner = CelsiusAirConditioner()
    air_conditioner.entity_id = "climate.office"
    # The real actions of Home Assistant, which refuse what is out of range.
    await hass.data["climate"].async_add_entities([air_conditioner])

    await add_from_the_form(hass, "climate.office")
    await hass.services.async_call(
        DOMAIN,
        "start_timer",
        {"entity_id": "sensor.climate_office_timer", "minutes": 60},
        blocking=True,
    )
    await hass.async_block_till_done()

    sensor = hass.states.get("sensor.climate_office_timer")
    assert sensor.attributes["last_error"] is None
    state = hass.states.get("climate.office")
    assert state.state == "cool"
    assert state.attributes["temperature"] == 70
    assert air_conditioner.target_temperature == pytest.approx(21.1, abs=0.1)


async def test_the_form_asks_for_fahrenheit(
    hass: HomeAssistant, climates: Climates, fahrenheit: None
) -> None:
    entry = await setup_entry(hass, [])
    result = await hass.config_entries.subentries.async_init(
        (entry.entry_id, SUBENTRY_DEVICE), context={"source": "user"}
    )

    key, field = next(
        (key, field)
        for key, field in result["data_schema"].schema.items()
        if key == "temperature"
    )
    assert key.description["suggested_value"] == 70
    assert field.config["unit_of_measurement"] == "°F"
    assert (field.config["min"], field.config["max"], field.config["step"]) == (
        41,
        95,
        0.5,
    )
    with pytest.raises(InvalidData):
        await hass.config_entries.subentries.async_configure(
            result["flow_id"], {"climate_entity": SALUS, "temperature": 21}
        )
    # Tenths of a degree are too fine for Fahrenheit.
    step_key, step_field = next(
        (key, field)
        for key, field in result["data_schema"].schema.items()
        if key == "temperature_step"
    )
    assert step_key.default() == "1"
    assert step_field.config["options"] == ["0.5", "1"]


async def test_the_comfort_temperature_entity_is_in_fahrenheit(
    hass: HomeAssistant, climates: Climates, fahrenheit: None
) -> None:
    entry = await setup_entry(hass, [SALUS_70])

    state = hass.states.get(NUMBER)
    assert float(state.state) == 70
    assert state.attributes["unit_of_measurement"] == "°F"
    assert [state.attributes[k] for k in ("min", "max", "step")] == [41, 95, 1]

    await hass.services.async_call(
        "number", "set_value", {"entity_id": NUMBER, "value": 72}, blocking=True
    )
    await hass.async_block_till_done()
    assert float(hass.states.get(NUMBER).state) == 72
    assert next(iter(entry.subentries.values())).data["temperature"] == 72


async def test_set_temperature_takes_fahrenheit(
    hass: HomeAssistant, climates: Climates, fahrenheit: None
) -> None:
    await setup_entry(hass, [SALUS_70])
    await act(hass, "start_timer", minutes=60)
    climates.clear()

    await act(hass, "set_temperature", temperature=72)
    assert climates.for_entity(SALUS)[-1] == ("set_temperature", {"temperature": 72.0})

    with pytest.raises(vol.Invalid):
        await act(hass, "set_temperature", temperature=21)


async def test_a_half_degree_change_of_the_comfort_temperature_reaches_the_device(
    hass: HomeAssistant, climates: Climates, fahrenheit: None
) -> None:
    await setup_entry(hass, [{**SALUS_70, "temperature_step": "0.5"}])
    await act(hass, "start_timer", minutes=60)
    climates.clear()

    await hass.services.async_call(
        "number", "set_value", {"entity_id": NUMBER, "value": 70.5}, blocking=True
    )
    await hass.async_block_till_done()

    assert climates.for_entity(SALUS)[-1] == ("set_temperature", {"temperature": 70.5})


async def test_a_step_saved_under_celsius_is_not_used_on_fahrenheit(
    hass: HomeAssistant, climates: Climates, fahrenheit: None
) -> None:
    await setup_entry(hass, [{**SALUS_70, "temperature_step": "0.1"}])

    assert hass.states.get(NUMBER).attributes["step"] == 1
    assert hass.states.get(SALUS_TIMER).attributes["temperature_step"] == 1


async def test_set_temperature_refuses_fahrenheit_values_on_celsius(
    hass: HomeAssistant, climates: Climates
) -> None:
    await setup_entry(hass, [SALUS_DEVICE])
    await act(hass, "start_timer", minutes=60)

    with pytest.raises(vol.Invalid):
        await act(hass, "set_temperature", temperature=72)


@pytest.mark.parametrize(
    ("reported", "corrected"), [(69.8, False), (72, True), (70.5, True)]
)
async def test_only_a_real_change_is_corrected_not_a_rounding(
    hass: HomeAssistant,
    climates: Climates,
    fahrenheit: None,
    reported: float,
    corrected: bool,
) -> None:
    """A device that works in Celsius reports 70 °F as 69.8."""
    await setup_entry(hass, [SALUS_70, {**AC_DEVICE, "temperature": 70.0}])
    await act(hass, "start_timer", minutes=60)
    state = hass.states.get(SALUS)
    hass.states.async_set(
        SALUS, state.state, {**state.attributes, "temperature": reported}
    )
    climates.clear()

    # Starting the timer again checks the device at once.
    await act(hass, "start_timer", minutes=60)

    assert bool(climates.for_entity(SALUS)) is corrected

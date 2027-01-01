"""Shared fixtures."""

from __future__ import annotations

from datetime import datetime
from typing import Any

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from homeassistant.core import HomeAssistant, ServiceCall, SupportsResponse
from homeassistant.exceptions import HomeAssistantError

from custom_components.thermostats_timers.const import DOMAIN, SUBENTRY_DEVICE

CALENDAR = "calendar.church"
SALUS = "climate.albinute"
AC = "climate.ac_kitchen"

SALUS_DEVICE = {
    "climate_entity": SALUS,
    "temperature": 21.0,
    "temperature_step": "0.5",
    "preset_mode": "Permanent Hold",
    "end_action": "preset",
    "end_preset": "Follow Schedule",
    "keywords": "albinute",
    "lead_time": {"hours": 2, "minutes": 0, "seconds": 0},
}
AC_DEVICE = {
    "climate_entity": AC,
    "temperature": 21.0,
    "temperature_step": "0.5",
    "hvac_mode": "cool",
    "end_action": "turn_off",
    "keywords": "sala mare, bucatarie",
    "lead_time": {"hours": 0, "minutes": 30, "seconds": 0},
}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Let Home Assistant load the integration from custom_components."""
    yield


class Climates:
    """Stands in for the climate entities and the calendar.

    Records the climate service calls and mirrors each into the state
    machine, like a real entity would. `events` is what the calendar returns.
    """

    def __init__(self, hass: HomeAssistant) -> None:
        self.hass = hass
        self.log: list[tuple[str, str, dict[str, Any]]] = []
        self.events: list[dict[str, Any]] = []
        # Set to make the calendar fail, as while Home Assistant starts.
        self.calendar_broken = False

    def install(self) -> None:
        for service in ("set_preset_mode", "set_temperature", "turn_on", "turn_off"):
            self.hass.services.async_register("climate", service, self._climate)
        self.hass.services.async_register(
            "calendar",
            "get_events",
            self._get_events,
            supports_response=SupportsResponse.ONLY,
        )
        self.hass.states.async_set(CALENDAR, "off")
        self.hass.states.async_set(
            SALUS,
            "heat",
            {
                "temperature": 17.0,
                "preset_mode": "Follow Schedule",
                "preset_modes": ["Follow Schedule", "Permanent Hold", "Off"],
                "hvac_modes": ["heat"],
                "friendly_name": "Albinute",
            },
        )
        self.hass.states.async_set(
            AC,
            "off",
            {
                "temperature": 24.0,
                "hvac_modes": ["off", "cool", "heat", "fan_only"],
                "friendly_name": "AC Kitchen",
            },
        )

    async def _climate(self, call: ServiceCall) -> None:
        entity_id = call.data["entity_id"]
        data = {k: v for k, v in call.data.items() if k != "entity_id"}
        old = self.hass.states.get(entity_id)
        if old is None or old.state == "unavailable":
            raise HomeAssistantError(f"{entity_id} is unavailable")
        self.log.append((entity_id, call.service, data))
        state, attributes = old.state, dict(old.attributes)
        if call.service == "turn_off":
            state = "off"
        elif call.service == "turn_on":
            state = "cool"
        elif call.service == "set_preset_mode":
            attributes["preset_mode"] = data["preset_mode"]
        elif call.service == "set_temperature":
            attributes["temperature"] = data["temperature"]
            state = data.get("hvac_mode", state)
        self.hass.states.async_set(entity_id, state, attributes)

    async def _get_events(self, call: ServiceCall) -> dict[str, Any]:
        if self.calendar_broken:
            raise HomeAssistantError("calendar not ready")
        return {call.data["entity_id"]: {"events": list(self.events)}}

    def add_event(self, start: datetime, end: datetime, **fields: str) -> None:
        self.events.append(
            {"start": start.isoformat(), "end": end.isoformat(), **fields}
        )

    def set_unavailable(self, entity_id: str) -> None:
        old = self.hass.states.get(entity_id)
        self._kept = (old.state, dict(old.attributes))
        self.hass.states.async_set(entity_id, "unavailable")

    def set_available(self, entity_id: str) -> None:
        self.hass.states.async_set(entity_id, *self._kept)

    def clear(self) -> None:
        self.log.clear()

    def for_entity(self, entity_id: str) -> list[tuple[str, dict[str, Any]]]:
        return [(svc, data) for eid, svc, data in self.log if eid == entity_id]


@pytest.fixture
def climates(hass: HomeAssistant) -> Climates:
    stand_in = Climates(hass)
    stand_in.install()
    return stand_in


async def setup_entry(
    hass: HomeAssistant,
    devices: list[dict[str, Any]],
    calendar: str | None = CALENDAR,
) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Thermostats Timers",
        data={"calendar": calendar} if calendar else {},
        subentries_data=[
            {
                "data": device,
                "subentry_type": SUBENTRY_DEVICE,
                "title": device["climate_entity"]
                .split(".")[1]
                .replace("_", " ")
                .title(),
                "unique_id": device["climate_entity"],
            }
            for device in devices
        ],
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry

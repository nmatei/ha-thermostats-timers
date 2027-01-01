"""Sensor: why a device is held at its comfort temperature. The card reads it."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_platform
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    ATTR_MINUTES,
    ATTR_SAVE,
    ATTR_TEMPERATURE_FIELD,
    DOMAIN,
    MAX_TIMER_MINUTES,
    SERVICE_CANCEL_TIMER,
    SERVICE_SET_TEMPERATURE,
    SERVICE_START_TIMER,
    STATES,
)
from .controller import TimersController
from .entity import DeviceEntity
from .temperature import temperature_range


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    controller: TimersController = hass.data[DOMAIN][entry.entry_id]
    for device in controller.devices.values():
        async_add_entities(
            [TimerSensor(controller, device, "timer")],
            config_subentry_id=device.subentry_id,
        )

    def in_range(value: float) -> float:
        # Read at each call: the action stays registered if the unit changes.
        temperatures = temperature_range(hass)
        return vol.Range(min=temperatures.minimum, max=temperatures.maximum)(value)

    platform = entity_platform.async_get_current_platform()
    platform.async_register_entity_service(
        SERVICE_START_TIMER,
        {
            vol.Required(ATTR_MINUTES): vol.All(
                vol.Coerce(float), vol.Range(min=1, max=MAX_TIMER_MINUTES)
            )
        },
        "async_start_timer",
    )
    platform.async_register_entity_service(
        SERVICE_CANCEL_TIMER, None, "async_cancel_timer"
    )
    platform.async_register_entity_service(
        SERVICE_SET_TEMPERATURE,
        {
            vol.Required(ATTR_TEMPERATURE_FIELD): vol.All(vol.Coerce(float), in_range),
            vol.Optional(ATTR_SAVE, default=False): bool,
        },
        "async_set_temperature",
    )


class TimerSensor(DeviceEntity, SensorEntity):
    """idle, timer, calendar or both. Attributes carry the end times."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options = STATES
    _attr_icon = "mdi:timer-outline"

    @property
    def native_value(self) -> str:
        return self.device.state

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        device = self.device
        event = device.event
        return {
            "climate_entity": device.climate_entity,
            "device_icon": device.icon,
            "temperature": device.temperature,
            "temperature_step": device.step,
            "temperature_override": device.temperature_override,
            "timer_ends_at": device.timer_ends_at.isoformat()
            if device.timer_ends_at
            else None,
            "timer_minutes": device.timer_minutes,
            "calendar_starts_at": event.start.isoformat() if event else None,
            "calendar_ends_at": event.end.isoformat() if event else None,
            "event_summary": event.summary if event else None,
            "last_error": device.last_error,
        }

    async def async_start_timer(self, minutes: float) -> None:
        await self.controller.async_start_timer(self.device, minutes)

    async def async_cancel_timer(self) -> None:
        await self.controller.async_cancel_timer(self.device)

    async def async_set_temperature(
        self, temperature: float, save: bool = False
    ) -> None:
        await self.controller.async_set_temperature(self.device, temperature, save)

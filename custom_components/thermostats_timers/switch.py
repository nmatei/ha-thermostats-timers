"""Switch: whether a device starts on its own for calendar events."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN
from .controller import TimersController
from .entity import DeviceEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    controller: TimersController = hass.data[DOMAIN][entry.entry_id]
    for device in controller.devices.values():
        async_add_entities(
            [CalendarSwitch(controller, device, "calendar")],
            config_subentry_id=device.subentry_id,
        )


class CalendarSwitch(DeviceEntity, SwitchEntity):
    """Off: calendar events are ignored for this device; timers still work."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:calendar-clock"

    @property
    def is_on(self) -> bool:
        return self.device.calendar_enabled

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.controller.async_set_calendar_enabled(self.device, True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.controller.async_set_calendar_enabled(self.device, False)

"""Base entity bound to one device of the controller."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import DOMAIN
from .controller import Device, TimersController


class DeviceEntity(Entity):
    """Entity that mirrors a device's state and updates when it changes."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, controller: TimersController, device: Device, key: str) -> None:
        self.controller = controller
        self.device = device
        self._attr_translation_key = key
        self._attr_unique_id = f"{device.subentry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device.subentry_id)},
            name=device.name,
            manufacturer="Thermostats Timers",
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            self.controller.async_add_listener(self.async_write_ha_state)
        )

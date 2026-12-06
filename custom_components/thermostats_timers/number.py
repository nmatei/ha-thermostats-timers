"""Number: the comfort temperature of a device."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN, MAX_TEMPERATURE, MIN_TEMPERATURE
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
            [ComfortTemperature(controller, device, "comfort_temperature")],
            config_subentry_id=device.subentry_id,
        )


class ComfortTemperature(DeviceEntity, NumberEntity):
    """Temperature set while a timer or event is active."""

    _attr_device_class = NumberDeviceClass.TEMPERATURE
    _attr_entity_category = EntityCategory.CONFIG
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_min_value = MIN_TEMPERATURE
    _attr_native_max_value = MAX_TEMPERATURE
    _attr_native_step = 0.5
    _attr_mode = NumberMode.BOX

    @property
    def native_value(self) -> float:
        return self.device.temperature

    async def async_set_native_value(self, value: float) -> None:
        await self.controller.async_set_temperature(self.device, value)

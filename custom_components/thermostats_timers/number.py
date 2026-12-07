"""Numbers: the comfort temperature and the lead time of a device."""

from __future__ import annotations

from homeassistant.components.number import NumberDeviceClass, NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory, UnitOfTemperature, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    CONF_LEAD_TIME,
    CONF_TEMPERATURE,
    DOMAIN,
    MAX_LEAD_MINUTES,
    MAX_TEMPERATURE,
    MIN_TEMPERATURE,
)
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
            [
                ComfortTemperature(controller, device, "comfort_temperature"),
                LeadTime(controller, device, "lead_time"),
            ],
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
        await self.controller.async_set_setting(self.device, CONF_TEMPERATURE, value)


class LeadTime(DeviceEntity, NumberEntity):
    """How long before an event the device turns on, in minutes."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:clock-start"
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_native_min_value = 0
    _attr_native_max_value = MAX_LEAD_MINUTES
    _attr_native_step = 5
    _attr_mode = NumberMode.BOX

    @property
    def native_value(self) -> float:
        return self.device.lead.total_seconds() / 60

    async def async_set_native_value(self, value: float) -> None:
        minutes = round(value)
        # Stored the way the form's duration field stores it.
        await self.controller.async_set_setting(
            self.device,
            CONF_LEAD_TIME,
            {"hours": minutes // 60, "minutes": minutes % 60, "seconds": 0},
        )

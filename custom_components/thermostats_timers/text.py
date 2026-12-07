"""Texts: the calendar keywords, months and icon of a device."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_ICON, CONF_KEYWORDS, CONF_MONTHS, DOMAIN
from .controller import TimersController
from .entity import DeviceEntity
from .schedule import format_months, parse_months


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    controller: TimersController = hass.data[DOMAIN][entry.entry_id]
    for device in controller.devices.values():
        async_add_entities(
            [
                Keywords(controller, device, "keywords"),
                Months(controller, device, "months"),
                Icon(controller, device, "icon"),
            ],
            config_subentry_id=device.subentry_id,
        )


class Keywords(DeviceEntity, TextEntity):
    """Keywords as in the form: separated by commas."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:tag-text-outline"

    @property
    def native_value(self) -> str:
        return self.device.keywords_text

    async def async_set_value(self, value: str) -> None:
        await self.controller.async_set_setting(
            self.device, CONF_KEYWORDS, value.strip()
        )


class Months(DeviceEntity, TextEntity):
    """Months with calendar start, as ranges: "10-4". Empty: all year."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:calendar-month"

    @property
    def native_value(self) -> str:
        return format_months(self.device.months)

    async def async_set_value(self, value: str) -> None:
        try:
            months = parse_months(value)
        except ValueError as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="invalid_months",
                translation_placeholders={"value": value},
            ) from err
        # Stored the way the form's month list stores it.
        await self.controller.async_set_setting(
            self.device, CONF_MONTHS, [str(month) for month in months]
        )


class Icon(DeviceEntity, TextEntity):
    """The icon the card shows for the device, e.g. "mdi:bee". Empty: the entity's."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_pattern = r"^([a-z0-9_-]+:[a-z0-9_-]+)?$"

    @property
    def icon(self) -> str:
        # Shows itself, so the device is recognised on its page.
        return self.device.icon or "mdi:image-off-outline"

    @property
    def native_value(self) -> str:
        return self.device.icon or ""

    async def async_set_value(self, value: str) -> None:
        await self.controller.async_set_setting(self.device, CONF_ICON, value)

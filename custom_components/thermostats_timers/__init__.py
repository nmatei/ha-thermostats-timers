"""Thermostats Timers: comfort temperature by timer and by calendar event."""

from __future__ import annotations

import hashlib
from pathlib import Path

from homeassistant.components import frontend
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import CARD_FILENAME, CARD_URL, DOMAIN, PLATFORMS, VERSION
from .controller import TimersController, config_signature

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:8]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the dashboard card and load it in the frontend."""
    hass.data.setdefault(DOMAIN, {})
    card = Path(__file__).parent / "frontend" / CARD_FILENAME
    if card.is_file():
        await hass.http.async_register_static_paths(
            [StaticPathConfig(CARD_URL, str(card), cache_headers=False)]
        )
        # The frontend is always there on a real install; it is only an
        # "after" dependency so the integration also loads without it.
        if "frontend" in hass.config.components:
            # The address changes with the file, not only with the version:
            # browsers keep the card for a long time, and a card changed
            # without a version bump would not be picked up after an update.
            digest = await hass.async_add_executor_job(_digest, card)
            frontend.add_extra_js_url(hass, f"{CARD_URL}?v={VERSION}-{digest}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    controller = TimersController(hass, entry)
    hass.data[DOMAIN][entry.entry_id] = controller
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    await controller.async_start()
    entry.async_on_unload(entry.add_update_listener(_async_entry_updated))
    return True


async def _async_entry_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload when a device was added, removed or reconfigured."""
    controller: TimersController | None = hass.data[DOMAIN].get(entry.entry_id)
    if controller is None or controller.signature != config_signature(entry):
        await hass.config_entries.async_reload(entry.entry_id)
    else:
        await controller.async_settings_changed()


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        controller: TimersController = hass.data[DOMAIN].pop(entry.entry_id)
        await controller.async_stop()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Drop the stored timers together with the entry."""
    await TimersController(hass, entry).async_remove_storage()

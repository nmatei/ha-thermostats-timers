"""Holds each device at its comfort temperature while a timer or event asks for it."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from datetime import datetime, timedelta
from functools import partial
import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_TEMPERATURE,
    EVENT_HOMEASSISTANT_STARTED,
    STATE_OFF,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import (
    CALLBACK_TYPE,
    Event as HassEvent,
    HomeAssistant,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.event import (
    async_track_point_in_utc_time,
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from .const import (
    CALENDAR_REFRESH_MINUTES,
    CONF_CALENDAR,
    CONF_CLIMATE_ENTITY,
    CONF_END_ACTION,
    CONF_END_PRESET,
    CONF_HVAC_MODE,
    CONF_ICON,
    CONF_KEYWORDS,
    CONF_LEAD_TIME,
    CONF_MONTHS,
    CONF_PRESET_MODE,
    CONF_RECONCILE_MINUTES,
    CONF_TEMPERATURE,
    CONF_TEMPERATURE_STEP,
    DEFAULT_RECONCILE_MINUTES,
    DOMAIN,
    END_PRESET,
    END_TURN_OFF,
    LIVE_SETTINGS,
    MIN_RECONCILE_MINUTES,
    STATE_CALENDAR,
    STATE_IDLE,
    STATE_TIMER,
    STATE_TIMER_AND_CALENDAR,
    STORAGE_VERSION,
    SUBENTRY_DEVICE,
)
from .schedule import Event, current_event, in_months, next_change, parse_keywords
from .temperature import TemperatureRange, temperature_range

_LOGGER = logging.getLogger(__name__)

_NOT_READY = (STATE_UNAVAILABLE, STATE_UNKNOWN)


def config_signature(entry: ConfigEntry) -> dict[str, Any]:
    """Everything that needs a reload when it changes.

    The settings changed on the device page are left out: a reload would
    tear the entity down under its own call. `async_settings_changed` takes
    them over instead.
    """
    return {
        "data": dict(entry.data),
        "devices": {
            subentry_id: {
                "title": subentry.title,
                **{k: v for k, v in subentry.data.items() if k not in LIVE_SETTINGS},
            }
            for subentry_id, subentry in entry.subentries.items()
        },
    }


class Device:
    """One thermostat or air conditioner, its settings and why it is on."""

    def __init__(
        self,
        subentry_id: str,
        name: str,
        config: dict[str, Any],
        temperatures: TemperatureRange,
    ) -> None:
        self.subentry_id = subentry_id
        self.temperatures = temperatures
        self.name = name
        self.climate_entity: str = config[CONF_CLIMATE_ENTITY]
        self.hvac_mode: str | None = config.get(CONF_HVAC_MODE) or None
        self.preset_mode: str | None = config.get(CONF_PRESET_MODE) or None
        # What the entity accepts; the card and the number entity step by it.
        # A step the unit does not offer (saved before the unit changed) is ignored.
        step = float(config.get(CONF_TEMPERATURE_STEP) or temperatures.step)
        self.step = step if step in temperatures.steps else temperatures.step
        self.end_action: str = config.get(CONF_END_ACTION) or END_TURN_OFF
        self.end_preset: str | None = config.get(CONF_END_PRESET) or None
        self.reconcile_minutes = max(
            MIN_RECONCILE_MINUTES,
            int(config.get(CONF_RECONCILE_MINUTES) or DEFAULT_RECONCILE_MINUTES),
        )
        self.apply_settings(config)

        self.timer_ends_at: datetime | None = None
        self.timer_minutes: int | None = None
        # The matching calendar event the device is on for, if any.
        self.event: Event | None = None
        self.calendar_enabled = True
        # True from the moment the comfort settings are applied until the end
        # action succeeded. Stored, so a restart still knows it has to revert.
        self.active = False
        # Chosen on the card for as long as the device is active; dropped with
        # `active`, once the end action succeeded.
        self.temperature_override: float | None = None
        self.last_error: str | None = None

    def apply_settings(self, config: dict[str, Any]) -> None:
        """The settings that change without a reload (`LIVE_SETTINGS`)."""
        self.temperature = float(
            config.get(CONF_TEMPERATURE) or self.temperatures.default
        )
        self.icon: str | None = config.get(CONF_ICON) or None
        self.keywords_text: str = config.get(CONF_KEYWORDS) or ""
        self.keywords = parse_keywords(self.keywords_text)
        lead = config.get(CONF_LEAD_TIME) or {}
        self.lead = timedelta(
            hours=lead.get("hours", 0), minutes=lead.get("minutes", 0)
        )
        self.months = [int(month) for month in config.get(CONF_MONTHS) or []]

    @property
    def target(self) -> float:
        """The temperature an active device is held at."""
        if self.temperature_override is not None:
            return self.temperature_override
        return self.temperature

    @property
    def state(self) -> str:
        if self.timer_ends_at and self.event:
            return STATE_TIMER_AND_CALENDAR
        if self.timer_ends_at:
            return STATE_TIMER
        if self.event:
            return STATE_CALENDAR
        return STATE_IDLE

    def as_stored(self) -> dict[str, Any]:
        return {
            # The end time is stored, not the remaining time, so a restart
            # neither extends nor loses a timer.
            "timer_ends_at": self.timer_ends_at.isoformat()
            if self.timer_ends_at
            else None,
            "timer_minutes": self.timer_minutes,
            "active": self.active,
            "temperature_override": self.temperature_override,
            "calendar_enabled": self.calendar_enabled,
        }

    def restore(self, stored: dict[str, Any]) -> None:
        ends_at = dt_util.parse_datetime(stored.get("timer_ends_at") or "")
        if ends_at is not None:
            self.timer_ends_at = dt_util.as_utc(ends_at)
            self.timer_minutes = stored.get("timer_minutes")
        self.active = bool(stored.get("active", False))
        override = stored.get("temperature_override")
        self.temperature_override = float(override) if override is not None else None
        self.calendar_enabled = bool(stored.get("calendar_enabled", True))


class TimersController:
    """All devices of one config entry and the calendar they follow."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.calendar: str | None = entry.data.get(CONF_CALENDAR) or None
        self.signature = config_signature(entry)
        self.devices: dict[str, Device] = {
            subentry_id: Device(
                subentry_id,
                subentry.title,
                dict(subentry.data),
                temperature_range(hass),
            )
            for subentry_id, subentry in entry.subentries.items()
            if subentry.subentry_type == SUBENTRY_DEVICE
        }
        self.events: list[Event] = []
        # False until the calendar was read once: until then nobody knows
        # whether an event is running, so nothing is turned off because of it.
        self._calendar_loaded = False
        self._store: Store[dict[str, Any]] = Store(
            hass, STORAGE_VERSION, f"{DOMAIN}.{entry.entry_id}"
        )
        self._lock = asyncio.Lock()
        self._listeners: list[Callable[[], None]] = []
        self._unsubs: list[CALLBACK_TYPE] = []
        self._next_unsub: CALLBACK_TYPE | None = None

    # --- lifecycle -----------------------------------------------------------

    async def async_start(self) -> None:
        stored = (await self._store.async_load() or {}).get("devices", {})
        for subentry_id, device in self.devices.items():
            if isinstance(stored.get(subentry_id), dict):
                device.restore(stored[subentry_id])

        self._unsubs.append(
            async_track_time_interval(
                self.hass,
                self._handle_refresh,
                timedelta(minutes=CALENDAR_REFRESH_MINUTES),
            )
        )
        for device in self.devices.values():
            self._unsubs.append(
                async_track_time_interval(
                    self.hass,
                    partial(self._handle_reconcile, device),
                    timedelta(minutes=device.reconcile_minutes),
                )
            )
        climates = [device.climate_entity for device in self.devices.values()]
        if climates:
            self._unsubs.append(
                async_track_state_change_event(
                    self.hass, climates, self._handle_climate_change
                )
            )
        if self.calendar:
            self._unsubs.append(
                async_track_state_change_event(
                    self.hass, [self.calendar], self._handle_refresh
                )
            )
        if not self.hass.is_running:
            # While Home Assistant starts the calendar may not answer yet.
            self._unsubs.append(
                self.hass.bus.async_listen_once(
                    EVENT_HOMEASSISTANT_STARTED, self._handle_refresh
                )
            )
        await self._refresh_calendar()
        # Also ends timers that ran out while Home Assistant was down, and
        # reverts devices left on with nothing asking for it any more.
        await self.async_evaluate(reconcile=True)

    async def async_stop(self) -> None:
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()
        if self._next_unsub:
            self._next_unsub()
            self._next_unsub = None

    async def async_remove_storage(self) -> None:
        await self._store.async_remove()

    @callback
    def async_add_listener(self, listener: Callable[[], None]) -> CALLBACK_TYPE:
        self._listeners.append(listener)

        @callback
        def remove() -> None:
            self._listeners.remove(listener)

        return remove

    @callback
    def _notify(self) -> None:
        for listener in list(self._listeners):
            listener()

    async def _save(self) -> None:
        await self._store.async_save(
            {"devices": {d.subentry_id: d.as_stored() for d in self.devices.values()}}
        )

    # --- what the entities and actions call ----------------------------------

    async def async_start_timer(self, device: Device, minutes: float) -> None:
        """Start a timer; one already running is replaced."""
        device.timer_minutes = round(minutes)
        device.timer_ends_at = dt_util.utcnow() + timedelta(minutes=minutes)
        await self._save()
        await self.async_evaluate(reconcile=True)

    async def async_cancel_timer(self, device: Device) -> None:
        device.timer_ends_at = None
        device.timer_minutes = None
        await self._save()
        await self.async_evaluate()

    async def async_set_temperature(
        self, device: Device, temperature: float, save: bool
    ) -> None:
        """Hold the device at another temperature, or make it the comfort one."""
        if save:
            device.temperature_override = None
            await self._save()
            await self.async_set_setting(device, CONF_TEMPERATURE, temperature)
            return
        if device.timer_ends_at is None and device.event is None:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key="not_active"
            )
        device.temperature_override = temperature
        await self._save()
        await self.async_evaluate(reconcile=device)

    async def async_set_setting(self, device: Device, key: str, value: Any) -> None:
        """Write one of `LIVE_SETTINGS` into the subentry; empty removes it."""
        subentry = self.entry.subentries[device.subentry_id]
        data = {k: v for k, v in subentry.data.items() if k != key}
        if value not in (None, "", []):
            data[key] = value
        self.hass.config_entries.async_update_subentry(self.entry, subentry, data=data)
        await self.async_settings_changed()

    async def async_settings_changed(self) -> None:
        """Take over the settings that `config_signature` leaves out."""
        before = self._longest_lead()
        for device in self.devices.values():
            if subentry := self.entry.subentries.get(device.subentry_id):
                device.apply_settings(dict(subentry.data))
        if self._longest_lead() > before:
            # Events further ahead count now.
            await self._refresh_calendar()
        await self.async_evaluate(reconcile=True)

    def _longest_lead(self) -> timedelta:
        return max((d.lead for d in self.devices.values()), default=timedelta())

    async def async_set_calendar_enabled(self, device: Device, enabled: bool) -> None:
        device.calendar_enabled = enabled
        await self._save()
        await self.async_evaluate()

    # --- evaluation ----------------------------------------------------------

    async def async_evaluate(self, reconcile: bool | Device = False) -> None:
        """Turn each device on or back, according to its timer and events.

        With `reconcile`, a device that is on is also checked against its
        comfort settings and corrected: every device, or only the one given.
        """
        async with self._lock:
            now = dt_util.utcnow()
            changed = False
            for device in self.devices.values():
                if device.timer_ends_at and device.timer_ends_at <= now:
                    device.timer_ends_at = None
                    device.timer_minutes = None
                    changed = True
                device.event = self._calendar_event(device, now)
                wanted = (
                    device.timer_ends_at is not None
                    or device.event is not None
                    or (device.active and self._calendar_unknown(device))
                )
                if wanted:
                    check = reconcile is True or reconcile is device
                    if not device.active or (check and self._drifted(device)):
                        await self._apply_comfort(device)
                    if not device.active:
                        # Also when applying failed: the device then counts as
                        # drifted and is corrected once it answers again.
                        device.active = True
                        changed = True
                elif device.active and await self._apply_end(device):
                    device.active = False
                    device.temperature_override = None
                    changed = True
            if changed:
                await self._save()
            self._arm(now)
            self._notify()

    def _calendar_follows(self, device: Device) -> bool:
        return bool(self.calendar and device.calendar_enabled and device.keywords)

    def _calendar_unknown(self, device: Device) -> bool:
        return self._calendar_follows(device) and not self._calendar_loaded

    def _calendar_event(self, device: Device, now: datetime) -> Event | None:
        if not self._calendar_follows(device):
            return None
        if not in_months(device.months, dt_util.as_local(now).month):
            return None
        return current_event(self.events, device.keywords, device.lead, now)

    @callback
    def _arm(self, now: datetime) -> None:
        """Wake up at the next moment a timer ends or an event starts or ends."""
        if self._next_unsub:
            self._next_unsub()
            self._next_unsub = None
        moments: list[datetime] = []
        for device in self.devices.values():
            if device.timer_ends_at:
                moments.append(device.timer_ends_at)
            if self._calendar_follows(device):
                moment = next_change(self.events, device.keywords, device.lead, now)
                if moment:
                    moments.append(moment)
        if moments:
            self._next_unsub = async_track_point_in_utc_time(
                self.hass, self._handle_moment, min(moments)
            )

    async def _handle_moment(self, _now: datetime) -> None:
        self._next_unsub = None
        await self.async_evaluate()

    async def _handle_refresh(self, _event: Any = None) -> None:
        await self._refresh_calendar()
        await self.async_evaluate()

    async def _handle_reconcile(self, device: Device, _now: datetime) -> None:
        await self.async_evaluate(reconcile=device)

    async def _handle_climate_change(self, event: HassEvent) -> None:
        """A device that could not be reached answers again: catch up."""
        old = event.data.get("old_state")
        new = event.data.get("new_state")
        was_ready = old is not None and old.state not in _NOT_READY
        is_ready = new is not None and new.state not in _NOT_READY
        if is_ready and not was_ready:
            await self.async_evaluate(reconcile=True)

    # --- calendar ------------------------------------------------------------

    async def _refresh_calendar(self) -> None:
        if not self.calendar:
            return
        now = dt_util.utcnow()
        longest = self._longest_lead()
        try:
            response = await self.hass.services.async_call(
                "calendar",
                "get_events",
                {
                    ATTR_ENTITY_ID: self.calendar,
                    "start_date_time": now.isoformat(),
                    "end_date_time": (now + longest + timedelta(days=1)).isoformat(),
                },
                blocking=True,
                return_response=True,
            )
        except (HomeAssistantError, vol.Invalid) as err:
            # The events read before stay in use.
            _LOGGER.warning("Could not read %s: %s", self.calendar, err)
            return
        if not response or self.calendar not in response:
            _LOGGER.warning("%s returned no answer", self.calendar)
            return
        self.events = [
            event
            for raw in response[self.calendar].get("events", [])
            if (event := _parse_event(raw)) is not None
        ]
        self._calendar_loaded = True

    # --- driving the climate entity -------------------------------------------

    def _ready_state(self, device: Device):
        state = self.hass.states.get(device.climate_entity)
        if state is None or state.state in _NOT_READY:
            return None
        return state

    def _drifted(self, device: Device) -> bool:
        """True if the device is not at its comfort settings."""
        state = self._ready_state(device)
        if state is None:
            return False
        if (
            device.preset_mode
            and state.attributes.get("preset_mode") != device.preset_mode
        ):
            return True
        if device.hvac_mode and state.state != device.hvac_mode:
            return True
        if state.state == STATE_OFF and device.end_action == END_TURN_OFF:
            return True
        target = state.attributes.get(ATTR_TEMPERATURE)
        return (
            target is not None
            and abs(float(target) - device.target) > device.temperatures.tolerance
        )

    async def _call(self, device: Device, service: str, **data: Any) -> None:
        await self.hass.services.async_call(
            "climate",
            service,
            {ATTR_ENTITY_ID: device.climate_entity, **data},
            blocking=True,
        )

    async def _apply_comfort(self, device: Device) -> bool:
        state = self._ready_state(device)
        if state is None:
            device.last_error = "unavailable"
            return False
        try:
            if device.preset_mode:
                await self._call(
                    device, "set_preset_mode", preset_mode=device.preset_mode
                )
            if state.state == STATE_OFF and (
                device.hvac_mode or device.end_action == END_TURN_OFF
            ):
                await self._call(device, "turn_on")
            data: dict[str, Any] = {ATTR_TEMPERATURE: device.target}
            if device.hvac_mode:
                data["hvac_mode"] = device.hvac_mode
            await self._call(device, "set_temperature", **data)
        except (HomeAssistantError, vol.Invalid) as err:
            _LOGGER.warning(
                "%s: could not apply comfort settings: %s", device.name, err
            )
            device.last_error = str(err)
            return False
        device.last_error = None
        return True

    async def _apply_end(self, device: Device) -> bool:
        if self._ready_state(device) is None:
            device.last_error = "unavailable"
            return False
        try:
            if device.end_action == END_PRESET and device.end_preset:
                await self._call(
                    device, "set_preset_mode", preset_mode=device.end_preset
                )
            else:
                await self._call(device, "turn_off")
        except (HomeAssistantError, vol.Invalid) as err:
            _LOGGER.warning("%s: could not revert: %s", device.name, err)
            device.last_error = str(err)
            return False
        device.last_error = None
        return True


def _parse_event(raw: dict[str, Any]) -> Event | None:
    """An event from calendar.get_events; all-day events are left out."""
    start, end = str(raw.get("start", "")), str(raw.get("end", ""))
    if "T" not in start or "T" not in end:
        return None
    start_at, end_at = dt_util.parse_datetime(start), dt_util.parse_datetime(end)
    if start_at is None or end_at is None:
        return None
    return Event(
        start=dt_util.as_utc(start_at),
        end=dt_util.as_utc(end_at),
        summary=raw.get("summary") or "",
        location=raw.get("location") or "",
        description=raw.get("description") or "",
    )

"""Config flow: the calendar on the entry, one subentry per device.

A device takes two forms: what it is and when it runs, then how it is
switched to comfort and back. The second form offers the modes and presets
the chosen climate entity reports.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    SOURCE_USER,
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    ConfigSubentryFlow,
    SubentryFlowResult,
)
from homeassistant.const import STATE_OFF
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    ALL_MONTHS,
    CONF_CALENDAR,
    CONF_CLIMATE_ENTITY,
    CONF_COPY_FROM,
    CONF_END_ACTION,
    CONF_END_PRESET,
    CONF_HVAC_MODE,
    CONF_ICON,
    CONF_KEYWORDS,
    CONF_LEAD_TIME,
    CONF_MONTHS,
    CONF_NAME,
    CONF_PRESET_MODE,
    CONF_RECONCILE_MINUTES,
    CONF_TEMPERATURE,
    CONF_TEMPERATURE_STEP,
    DEFAULT_RECONCILE_MINUTES,
    DOMAIN,
    END_ACTIONS,
    END_PRESET,
    END_TURN_OFF,
    MAX_RECONCILE_MINUTES,
    MIN_RECONCILE_MINUTES,
    SUBENTRY_DEVICE,
)
from .temperature import TemperatureRange, temperature_range

TITLE = "Thermostats Timers"

_ENTRY_SCHEMA = vol.Schema(
    {
        vol.Optional(CONF_CALENDAR): selector.EntitySelector(
            selector.EntitySelectorConfig(domain="calendar")
        )
    }
)


def _step_text(step: float) -> str:
    """0.5 → "0.5", 1.0 → "1": the values of the step dropdown."""
    return f"{step:g}"


def _on_step(value: float, step: float) -> bool:
    """Whether `value` is a multiple of `step`, allowing for float noise."""
    ratio = value / step
    return abs(ratio - round(ratio)) < 1e-6


def _device_schema(temperatures: TemperatureRange) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(CONF_CLIMATE_ENTITY): selector.EntitySelector(
                selector.EntitySelectorConfig(domain="climate")
            ),
            vol.Optional(CONF_NAME): selector.TextSelector(),
            vol.Optional(CONF_ICON): selector.IconSelector(),
            vol.Required(CONF_TEMPERATURE): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=temperatures.minimum,
                    max=temperatures.maximum,
                    # The finest step: the form does not know the device's yet.
                    step=min(temperatures.steps),
                    unit_of_measurement=temperatures.unit,
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
            # The default also covers a device added before the step existed.
            vol.Required(
                CONF_TEMPERATURE_STEP, default=_step_text(temperatures.step)
            ): _dropdown([_step_text(step) for step in temperatures.steps]),
            vol.Optional(CONF_KEYWORDS): selector.TextSelector(),
            vol.Optional(CONF_LEAD_TIME): selector.DurationSelector(
                selector.DurationSelectorConfig(enable_day=False)
            ),
            vol.Optional(CONF_MONTHS): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=ALL_MONTHS,
                    multiple=True,
                    translation_key="months",
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Optional(CONF_RECONCILE_MINUTES): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=MIN_RECONCILE_MINUTES,
                    max=MAX_RECONCILE_MINUTES,
                    step=1,
                    unit_of_measurement="min",
                    mode=selector.NumberSelectorMode.BOX,
                )
            ),
        }
    )


def _device_defaults(temperatures: TemperatureRange) -> dict[str, Any]:
    return {
        CONF_TEMPERATURE: temperatures.default,
        CONF_LEAD_TIME: {"hours": 2, "minutes": 0, "seconds": 0},
        CONF_MONTHS: ALL_MONTHS,
        CONF_RECONCILE_MINUTES: DEFAULT_RECONCILE_MINUTES,
    }


def _dropdown(options: list[str], translation_key: str | None = None):
    config = selector.SelectSelectorConfig(
        options=options, mode=selector.SelectSelectorMode.DROPDOWN
    )
    if translation_key:
        config["translation_key"] = translation_key
    return selector.SelectSelector(config)


class ThermostatsTimersConfigFlow(ConfigFlow, domain=DOMAIN):
    """The entry itself only holds the calendar to follow."""

    VERSION = 1

    @classmethod
    @callback
    def async_get_supported_subentry_types(
        cls, config_entry: ConfigEntry
    ) -> dict[str, type[ConfigSubentryFlow]]:
        return {SUBENTRY_DEVICE: DeviceSubentryFlow}

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title=TITLE, data=user_input)
        return self.async_show_form(step_id="user", data_schema=_ENTRY_SCHEMA)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        if user_input is not None:
            return self.async_update_reload_and_abort(entry, data=user_input)
        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(_ENTRY_SCHEMA, entry.data),
        )


class DeviceSubentryFlow(ConfigSubentryFlow):
    """Add or change one thermostat or air conditioner."""

    def __init__(self) -> None:
        # Values of the device being added or changed, both forms together.
        self._device: dict[str, Any] = {}
        # The values came from another device and may not fit this one.
        self._copied = False

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        """Offer to start from the settings of a device already there."""
        devices = self._get_entry().subentries
        self._device = _device_defaults(temperature_range(self.hass))
        if not devices:
            return await self.async_step_device()
        if user_input is not None:
            if source := devices.get(user_input.get(CONF_COPY_FROM, "")):
                self._copied = True
                self._device = {
                    key: value
                    for key, value in source.data.items()
                    if key != CONF_CLIMATE_ENTITY
                }
            return await self.async_step_device()
        options = [
            selector.SelectOptionDict(value=subentry_id, label=subentry.title)
            for subentry_id, subentry in devices.items()
        ]
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_COPY_FROM): selector.SelectSelector(
                        selector.SelectSelectorConfig(
                            options=options, mode=selector.SelectSelectorMode.DROPDOWN
                        )
                    )
                }
            ),
        )

    async def async_step_device(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        return await self._device_step("device", user_input)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        if not self._device:
            subentry = self._get_reconfigure_subentry()
            self._device = {**subentry.data, CONF_NAME: subentry.title}
        return await self._device_step("reconfigure", user_input)

    async def _device_step(
        self, step_id: str, user_input: dict[str, Any] | None
    ) -> SubentryFlowResult:
        temperatures = temperature_range(self.hass)
        schema = _device_schema(temperatures)
        errors: dict[str, str] = {}
        if user_input is not None:
            # A cleared optional field is missing from the input: drop it too.
            for key in schema.schema:
                self._device.pop(str(key), None)
            self._device.update(user_input)
            if self._climate_taken(user_input[CONF_CLIMATE_ENTITY]):
                errors[CONF_CLIMATE_ENTITY] = "already_configured"
            elif not _on_step(
                user_input[CONF_TEMPERATURE], float(user_input[CONF_TEMPERATURE_STEP])
            ):
                errors[CONF_TEMPERATURE] = "temperature_not_on_step"
            else:
                return await self.async_step_modes()
        elif self._device.get(CONF_TEMPERATURE_STEP) not in [
            _step_text(step) for step in temperatures.steps
        ]:
            # Saved under another unit: the form offers the default instead.
            self._device.pop(CONF_TEMPERATURE_STEP, None)
        return self.async_show_form(
            step_id=step_id,
            data_schema=self.add_suggested_values_to_schema(schema, self._device),
            errors=errors,
        )

    def _climate_taken(self, climate_entity: str) -> bool:
        own = (
            None
            if self.source == SOURCE_USER
            else self._get_reconfigure_subentry().subentry_id
        )
        return any(
            subentry.data.get(CONF_CLIMATE_ENTITY) == climate_entity
            for subentry_id, subentry in self._get_entry().subentries.items()
            if subentry_id != own
        )

    async def async_step_modes(
        self, user_input: dict[str, Any] | None = None
    ) -> SubentryFlowResult:
        climate_entity = self._device[CONF_CLIMATE_ENTITY]
        state = self.hass.states.get(climate_entity)
        attributes = state.attributes if state else {}
        presets = [str(p) for p in attributes.get("preset_modes") or []]
        hvac_modes = [
            str(m) for m in attributes.get("hvac_modes") or [] if m != STATE_OFF
        ]
        for key, options in (
            (CONF_PRESET_MODE, presets),
            (CONF_END_PRESET, presets),
            (CONF_HVAC_MODE, hvac_modes),
        ):
            if (value := self._device.get(key)) and value not in options:
                if self._copied:
                    # The device copied from had it, this one does not.
                    del self._device[key]
                else:
                    # Chosen earlier: stays selectable while the entity is
                    # not there to report it.
                    options.append(value)
        end_actions = END_ACTIONS if presets else [END_TURN_OFF]
        if self._device.get(CONF_END_ACTION) not in end_actions:
            self._device.pop(CONF_END_ACTION, None)

        fields: dict[Any, Any] = {}
        if hvac_modes:
            fields[vol.Optional(CONF_HVAC_MODE)] = _dropdown(hvac_modes)
        if presets:
            fields[vol.Optional(CONF_PRESET_MODE)] = _dropdown(presets)
        fields[vol.Required(CONF_END_ACTION)] = _dropdown(end_actions, "end_action")
        if presets:
            fields[vol.Optional(CONF_END_PRESET)] = _dropdown(presets)
        schema = vol.Schema(fields)
        mode_keys = [CONF_HVAC_MODE, CONF_PRESET_MODE, CONF_END_ACTION, CONF_END_PRESET]

        errors: dict[str, str] = {}
        if user_input is not None:
            for key in mode_keys:
                self._device.pop(key, None)
            self._device.update(user_input)
            if user_input[CONF_END_ACTION] == END_PRESET and not user_input.get(
                CONF_END_PRESET
            ):
                errors[CONF_END_PRESET] = "end_preset_required"
            else:
                return self._finish(attributes.get("friendly_name"))

        suggested = {
            CONF_END_ACTION: END_PRESET if presets else END_TURN_OFF,
            **{k: v for k, v in self._device.items() if k in mode_keys},
        }
        return self.async_show_form(
            step_id="modes",
            data_schema=self.add_suggested_values_to_schema(schema, suggested),
            errors=errors,
            description_placeholders={"entity": climate_entity},
        )

    def _finish(self, friendly_name: str | None) -> SubentryFlowResult:
        data = dict(self._device)
        climate_entity = data[CONF_CLIMATE_ENTITY]
        title = (data.pop(CONF_NAME, None) or "").strip() or (
            friendly_name or climate_entity
        )
        if self.source == SOURCE_USER:
            return self.async_create_entry(
                title=title, data=data, unique_id=climate_entity
            )
        return self.async_update_and_abort(
            self._get_entry(),
            self._get_reconfigure_subentry(),
            title=title,
            data=data,
            unique_id=climate_entity,
        )

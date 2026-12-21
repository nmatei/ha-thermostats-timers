"""Constants."""

from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "thermostats_timers"
VERSION = "0.1.0"
PLATFORMS = [Platform.SENSOR, Platform.NUMBER, Platform.SWITCH, Platform.TEXT]

CARD_FILENAME = "thermostats-timers-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILENAME}"

STORAGE_VERSION = 1

# Config entry.
CONF_CALENDAR = "calendar"

# One subentry per thermostat or air conditioner.
SUBENTRY_DEVICE = "device"
CONF_NAME = "name"
CONF_CLIMATE_ENTITY = "climate_entity"
CONF_TEMPERATURE = "temperature"
CONF_HVAC_MODE = "hvac_mode"
CONF_PRESET_MODE = "preset_mode"
CONF_END_ACTION = "end_action"
CONF_END_PRESET = "end_preset"
CONF_KEYWORDS = "keywords"
CONF_LEAD_TIME = "lead_time"
CONF_MONTHS = "months"
CONF_ICON = "icon"
CONF_RECONCILE_MINUTES = "reconcile_minutes"
# Only in the add form: the device whose settings the new one starts from.
CONF_COPY_FROM = "copy_from"
# Settings the entities on the device page change while running.
LIVE_SETTINGS = (
    CONF_TEMPERATURE,
    CONF_KEYWORDS,
    CONF_LEAD_TIME,
    CONF_MONTHS,
    CONF_ICON,
)

END_PRESET = "preset"
END_TURN_OFF = "turn_off"
END_ACTIONS = [END_PRESET, END_TURN_OFF]

DEFAULT_TEMPERATURE = 21.0
MIN_TEMPERATURE = 5.0
MAX_TEMPERATURE = 35.0
# Just under a day: the form's duration field has no days.
MAX_LEAD_MINUTES = 23 * 60 + 55
ALL_MONTHS = [str(month) for month in range(1, 13)]

# Sensor states: why the device is held at the comfort temperature.
STATE_IDLE = "idle"
STATE_TIMER = "timer"
STATE_CALENDAR = "calendar"
STATE_TIMER_AND_CALENDAR = "timer_and_calendar"
STATES = [STATE_IDLE, STATE_TIMER, STATE_CALENDAR, STATE_TIMER_AND_CALENDAR]

SERVICE_START_TIMER = "start_timer"
SERVICE_CANCEL_TIMER = "cancel_timer"
ATTR_MINUTES = "minutes"
SERVICE_SET_TEMPERATURE = "set_temperature"
ATTR_TEMPERATURE_FIELD = "temperature"
ATTR_SAVE = "save"
MAX_TIMER_MINUTES = 24 * 60

# How often the calendar is read again.
CALENDAR_REFRESH_MINUTES = 5
# How often an active device is checked against the comfort settings, unless
# the device sets its own.
DEFAULT_RECONCILE_MINUTES = 15
MIN_RECONCILE_MINUTES = 1
MAX_RECONCILE_MINUTES = 24 * 60

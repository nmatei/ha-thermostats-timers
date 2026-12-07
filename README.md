# Thermostats Timers

A Home Assistant integration, with its own dashboard card, that holds thermostats and air conditioners at a comfort temperature for a while: for a timer you start from the card, or ahead of the events in a calendar. When the time is up the device goes back to its schedule or turns off. Timers survive a restart.

![The card: one row per device, with the time left; the durations open on demand](docs/examples/thermostats-timers-card.png)

> **Status: early release.** Written for one installation (Salus thermostats, Midea and Daikin air conditioners, a Google calendar). It only uses the standard `climate` and `calendar` actions, so other brands should work; none have been tried.

## What it replaces

Without it, each room needs one automation per duration (set the temperature, wait, set it back) and a start and a stop automation for the calendar. The waiting is lost when Home Assistant restarts, which leaves the thermostat in manual mode. Here each device is one entry in a form, and the end time is stored.

## How it works

A device is **active** while a timer runs or a matching calendar event is near or under way. Both can overlap.

- When it becomes active, the integration sets the preset (if you chose one), turns the device on if it is off, and sets the comfort temperature, with the HVAC mode if you chose one.
- When the last timer or event is over, it runs the device's **end action**: return to a preset (for example *Follow Schedule*) or turn off.
- While active, the device is checked every 15 minutes (configurable per device, from 1 minute) and put back on its comfort settings if they were changed, and as soon as it answers again after being unreachable.

### Calendar

One calendar is chosen for the integration. Each device has keywords. An event counts for a device when its title, location or description contains one of them; capitals and diacritics do not matter (`albinute` matches `Albinuțe`).

A device turns on its **lead time** before the event starts and returns when the event ends. Give underfloor heating hours and an air conditioner minutes. You can limit the calendar to some months of the year per device, and switch it off per device. All-day events are ignored.

## Installation

Requires Home Assistant 2026.11 or newer.

1. Open **Settings → Marketplace**.
2. Under **Add from link**, enter `https://github.com/nmatei/ha-thermostats-timers` (or `nmatei/ha-thermostats-timers`). Connect your GitHub account if the dialog asks for it.
3. Install **Thermostats Timers** and restart Home Assistant.

To install manually instead, copy the `custom_components/thermostats_timers` folder into the `custom_components` folder of your Home Assistant configuration and restart.

## Setup

1. **Settings → Devices & services → Add integration → Thermostats Timers.** Pick the calendar, or leave it empty to use timers only.
2. On the integration's page press **Add device** for each thermostat or air conditioner:

| Field | Salus thermostat | Air conditioner |
|---|---|---|
| Thermostat or air conditioner | `climate.albinute` | `climate.midea_ac_kitchen` |
| Comfort temperature | 21 | 21 |
| Calendar keywords | `albinute` | `sala mare, bucatarie` |
| Start this long before the event | 2 h | 30 min |
| Months with calendar start | October – April | all |
| Check every | 15 min | 15 min |
| Mode while active | – | `cool` |
| Preset while active | `Permanent Hold` | – |
| When it ends | Return to a preset: `Follow Schedule` | Turn off |

The modes and presets offered are the ones the device reports. A device can be changed later with **Reconfigure**.

## Dashboard card

The card is installed with the integration. Add **Thermostats Timers** from the card picker, or in YAML:

```yaml
type: custom:thermostats-timers-card
title: Timers
# Optional. Without it, every device is shown, by name.
entities:
  - sensor.sanctuar_timer
  - sensor.albinute_timer
# Optional, in minutes. This is the default.
durations: [30, 60, 120, 180, 240]
```

- Each device is one row. The button at its right opens the durations; press one to start a timer, or to replace the one running. They close again once you chose.
- Each duration is a clock face, coloured as far as the hour hand travels in that time.
- While a timer runs, the time left counts down in the device's row, next to **✕**. Stopping asks first.
- A device that is on for a calendar event shows until when, and the event's title.
- Press the name to open the thermostat itself.

## Entities

Per device:

| Entity | What it is |
|---|---|
| `sensor.<device>_timer` | `idle`, `timer`, `calendar` or `timer_and_calendar`. Attributes: `timer_ends_at`, `timer_minutes`, `calendar_ends_at`, `event_summary`, `climate_entity`, `temperature`, `last_error`. |
| `number.<device>_comfort_temperature` | The comfort temperature. A change applies at once to an active device. |
| `switch.<device>_start_for_calendar_events` | Off: the device ignores the calendar. Timers still work. |

Actions, both on the timer sensor: `thermostats_timers.start_timer` (`minutes`) and `thermostats_timers.cancel_timer`.

To do more around an event than this integration does (fan speeds, lights), write an automation triggered by the timer sensor changing state.

## Behaviour worth knowing

- **A change made by hand on an active device is undone** within the device's check interval (15 minutes unless changed). Change the comfort temperature entity instead, or stop the timer.
- **The device does not return to "what it was before"**, but to the end action you chose. A thermostat that was on manual hold before the timer is on *Follow Schedule* after it.
- **Keywords are looked for in the title, location and description alike.** A keyword that is also an ordinary word in your event descriptions will match more than you mean.
- **After a restart** a timer that ran out in the meantime ends at startup. A device that was on for an event stays on until the calendar can be read again.
- **Do not run the old automations alongside** on the same device; they would undo each other.

## Development

```sh
python -m venv .venv && .venv/bin/pip install -r requirements_test.txt
.venv/bin/pytest

cd card && npm ci
npm run typecheck && npm test && npm run build
```

`npm run build` writes the card into `custom_components/thermostats_timers/frontend/`; that file is committed. To look at the card without Home Assistant, serve the repository root (`python3 -m http.server`) and open `card/test/test-page.html`.

# Thermostats Timers

[![Release](https://img.shields.io/github/v/release/nmatei/ha-thermostats-timers)](https://github.com/nmatei/ha-thermostats-timers/releases)
[![Downloads](https://img.shields.io/github/downloads/nmatei/ha-thermostats-timers/total)](https://github.com/nmatei/ha-thermostats-timers/releases)
[![Validate](https://github.com/nmatei/ha-thermostats-timers/actions/workflows/validate.yml/badge.svg)](https://github.com/nmatei/ha-thermostats-timers/actions/workflows/validate.yml)
[![Buy me a coffee](https://img.shields.io/badge/buy_me_a-coffee-yellow?logo=buymeacoffee&logoColor=white)](https://www.buymeacoffee.com/nmatei)

A Home Assistant integration, with its own dashboard card, that holds thermostats and air conditioners at a comfort temperature for a while: for a timer you start from the card, or ahead of the events in a calendar. When the time is up the device goes back to its schedule or turns off. Timers survive a restart.

<img src="docs/examples/card.png" width="496" alt="The card: a room on for a calendar event, an air conditioner with its durations open, a room with a running timer, and a room warming up for an event">

> **Status: early release.** Written for one installation (Salus thermostats, Midea and Daikin air conditioners, a Google calendar). It only uses the standard `climate` and `calendar` actions, so other brands should work; none have been tried.

## What it replaces

Without it, each room needs one automation per duration (set the temperature, wait, set it back) and a start and a stop automation for the calendar. The waiting is lost when Home Assistant restarts, which leaves the thermostat in manual mode. Here each device is one entry in a form, and the end time is stored.

## See it work

**Start a timer**, watch it count down, stop it early:

<img src="docs/examples/start-timer.gif" width="520" alt="Opening the durations of the living room, starting a 2 hour timer, then stopping it">

**Change the temperature**, only for now or as the new comfort temperature:

<img src="docs/examples/change-temperature.gif" width="520" alt="Raising the living room to 22.5 °C for the running timer, then saving it as the comfort temperature">

**Let the calendar do it.** The room warms up before the event (blue), stays on during it (green), then returns to its schedule:

<img src="docs/examples/calendar-event.gif" width="520" alt="A calendar event at 18:00 turns the living room on at 17:00 and returns it at 20:00">

## How it works

A device is **active** while a timer runs or a matching calendar event is near or under way. Both can overlap.

- When it becomes active, the integration sets the preset (if you chose one), turns the device on if it is off, and sets the comfort temperature, with the HVAC mode if you chose one.
- When the last timer or event is over, it runs the device's **end action**: return to a preset (for example *Follow Schedule*) or turn off.
- While active, the device is checked every 15 minutes (configurable per device, from 1 minute) and put back on its comfort settings if they were changed, and as soon as it answers again after being unreachable.

### Calendar

One calendar is chosen for the integration. Each device has keywords. An event counts for a device when its title, location or description contains one of them; capitals and diacritics do not matter (`albinute` matches `Albinuțe`).

A device turns on its **lead time** before the event starts and returns when the event ends. Give underfloor heating hours and an air conditioner minutes. You can limit the calendar to some months of the year per device, and switch it off per device. All-day events are ignored.

<!-- ha-marketplace:exclude-start -->
## Installation

Requires Home Assistant 2026.11 or newer.

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=nmatei&repository=ha-thermostats-timers&category=integration)

Press the button, or find it yourself:

1. Open **Settings → Marketplace**.
2. Search for **Thermostats Timers**.
3. Install it and restart Home Assistant.

To install manually instead, copy the `custom_components/thermostats_timers` folder into the `custom_components` folder of your Home Assistant configuration and restart.
<!-- ha-marketplace:exclude-end -->

## Setup

Temperatures are in the unit Home Assistant uses, °C or °F. If you change that unit later, set the comfort temperatures again: they are not converted.

1. **Settings → Devices & services → Add integration → Thermostats Timers.** Pick the calendar, or leave it empty to use timers only.
2. On the integration's page press **Add device** for each thermostat or air conditioner:

| Field | Salus thermostat | Air conditioner |
|---|---|---|
| Thermostat or air conditioner | `climate.living_room` | `climate.kitchen_ac` |
| Icon | `mdi:sofa` | – |
| Comfort temperature | 21 | 21 |
| Temperature step | 0.1 | 0.5 |
| Calendar keywords | `living room` | `kitchen, dinner` |
| Start this long before the event | 2 h | 30 min |
| Months with calendar start | October – April | all |
| Check every | 15 min | 15 min |
| Mode while active | – | `cool` |
| Preset while active | `Permanent Hold` | – |
| When it ends | Return to a preset: `Follow Schedule` | Turn off |

The modes and presets offered are the ones the device reports. The temperature step (0.1, 0.5 or 1 °C; 1 °F) is how much one press on the card, and the comfort temperature entity, changes the temperature: set what the device accepts. It is 0.5 °C (1 °F) unless you change it, and the comfort temperature must be a multiple of it. A new device can start as a copy of one already added. A device can be changed later with **Reconfigure**.

## Dashboard card

The card is installed with the integration. Add **Thermostats Timers** from the card picker, or in YAML:

```yaml
type: custom:thermostats-timers-card
title: Timers
# Optional. Without it, every device is shown, by name.
entities:
  - sensor.living_room_timer
  - sensor.kitchen_ac_timer
# Optional, in minutes. This is the default.
durations: [30, 60, 120, 180, 240]
```

- Each device is one row. The button at its right opens the durations; press one to start a timer, or to replace the one running. They close again once you chose.
- Each duration is a clock face, coloured as far as the hour hand travels in that time.
- While a timer runs, the time left counts down in the device's row, next to **✕**. Stopping asks first.
- A device that is on for a calendar event shows until when, and the event's title: blue before the event starts, green once it has.
- Press the set temperature (after the arrow) to change it. **Only now** holds it until the device returns; the save button makes it the comfort temperature. A device that is not active only offers the second.
- The icon is coloured while the device is really heating or cooling, whatever the reason.
- Press the name to open the thermostat itself.

The card follows your theme:

<img src="docs/examples/card-light.png" width="496" alt="The same card in a light theme">

## Entities

Per device:

| Entity | What it is |
|---|---|
| `sensor.<device>_timer` | `idle`, `timer`, `calendar` or `timer_and_calendar`. Attributes: `timer_ends_at`, `timer_minutes`, `calendar_starts_at`, `calendar_ends_at`, `event_summary`, `climate_entity`, `device_icon`, `temperature`, `temperature_step`, `temperature_override`, `last_error`. |
| `number.<device>_comfort_temperature` | The comfort temperature. A change applies at once to an active device. |
| `number.<device>_start_before_the_event` | The lead time, in minutes. |
| `text.<device>_calendar_keywords` | The keywords, separated by commas. |
| `text.<device>_months_with_calendar_start` | Months as numbers and ranges: `10-4`, or `10-4, 6`. Empty: all year. |
| `text.<device>_icon` | The icon on the card, for example `mdi:bee`. Empty: the thermostat's own. |
| `switch.<device>_start_for_calendar_events` | Off: the device ignores the calendar. Timers still work. |

Actions, all on the timer sensor:

| Action | Fields |
|---|---|
| `thermostats_timers.start_timer` | `minutes`. Replaces a running timer. |
| `thermostats_timers.cancel_timer` | – |
| `thermostats_timers.set_temperature` | `temperature`, and `save` (default off): off holds it until the device returns, on makes it the comfort temperature. Without `save` the device must be active. |

To do more around an event than this integration does (fan speeds, lights), write an automation triggered by the timer sensor changing state.

## Behaviour worth knowing

- **A change made by hand on an active device is undone** within the device's check interval (15 minutes unless changed). Change the comfort temperature entity instead, or stop the timer.
- **The device does not return to "what it was before"**, but to the end action you chose. A thermostat that was on manual hold before the timer is on *Follow Schedule* after it.
- **Keywords are looked for in the title, location and description alike.** A keyword that is also an ordinary word in your event descriptions will match more than you mean.
- **After a restart** a timer that ran out in the meantime ends at startup. A device that was on for an event stays on until the calendar can be read again.
- **Do not run other automations that set the same device** alongside; they would undo each other.

## Development

```sh
python -m venv .venv && .venv/bin/pip install -r requirements_test.txt
.venv/bin/pytest

cd card && npm ci && cd ..
scripts/format

cd card
npm run typecheck && npm test && npm run build
```

`npm run build` writes the card into `custom_components/thermostats_timers/frontend/`; that file is committed. To look at the card without Home Assistant, serve the repository root (`python3 -m http.server`) and open `card/test/test-page.html`. The pictures above are made from that page by [`card/test/record-demo.mjs`](card/test/record-demo.mjs). To try the integration in a Home Assistant of its own, see [docs/docker](docs/docker/README.md).

How a version is published: [docs/releasing.md](docs/releasing.md).

## Support

If this saves you some heating or some automations, you can [buy me a coffee](https://www.buymeacoffee.com/nmatei). Problems and ideas go to the [issues](https://github.com/nmatei/ha-thermostats-timers/issues).

[![Buy me a coffee](https://img.shields.io/badge/buy_me_a-coffee-yellow?logo=buymeacoffee&logoColor=white)](https://www.buymeacoffee.com/nmatei)


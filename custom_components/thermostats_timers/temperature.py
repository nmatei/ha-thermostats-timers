"""The temperatures a device can be given, in the unit Home Assistant uses.

Every temperature of the integration is in that unit: `climate.set_temperature`
expects it, and climate entities report in it.
"""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant


@dataclass(frozen=True)
class TemperatureRange:
    """The card has the same values, in `card/src/timers.ts`."""

    unit: UnitOfTemperature
    minimum: float
    maximum: float
    # The step a device starts with; it can be changed per device.
    step: float
    # The steps a device can be given.
    steps: tuple[float, ...]
    default: float
    # How far from its target a device may report before it is corrected.
    tolerance: float


CELSIUS = TemperatureRange(
    UnitOfTemperature.CELSIUS, 5.0, 35.0, 0.5, (0.1, 0.5, 1.0), 21.0, 0.01
)
# A device that works in Celsius reports 70 °F as 69.8: without the wider
# tolerance it would be sent its temperature again at every check. Fahrenheit
# goes in whole degrees: most devices report no finer, so a half degree would
# be sent again at every check.
FAHRENHEIT = TemperatureRange(
    UnitOfTemperature.FAHRENHEIT, 41.0, 95.0, 1.0, (1.0,), 70.0, 0.5
)


def temperature_range(hass: HomeAssistant) -> TemperatureRange:
    if hass.config.units.temperature_unit == UnitOfTemperature.FAHRENHEIT:
        return FAHRENHEIT
    return CELSIUS

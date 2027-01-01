/** Card logic that needs no browser: durations, labels, remaining time. */

export const DEFAULT_DURATIONS = [30, 60, 120, 180, 240];
export const MAX_DURATION = 24 * 60;
/** The ring is a clock face: once round is 12 hours. */
const FACE_MINUTES = 12 * 60;

/** The durations to offer, in minutes: valid, unique, ascending. */
export function durations(configured: unknown): number[] {
  const list = (Array.isArray(configured) ? configured : [])
    .map((value) => Math.round(Number(value)))
    .filter((value) => Number.isFinite(value) && value >= 1 && value <= MAX_DURATION);
  const unique = [...new Set(list)].sort((a, b) => a - b);
  return unique.length ? unique : DEFAULT_DURATIONS;
}

/** Durations typed in the card editor: "30, 60, 120". */
export function parseDurations(text: string): number[] {
  return durations(text.split(/[\s,;]+/).filter(Boolean));
}

/** How far the ring is coloured, as a share of a turn from 12 o'clock. */
export function turn(minutes: number): number {
  return Math.min(Math.max(minutes, 0), FACE_MINUTES) / FACE_MINUTES;
}

/** More than once round the clock: drawn with a second ring. */
export function twice(minutes: number): boolean {
  return minutes > FACE_MINUTES;
}

export interface DurationLabel {
  value: string;
  unit: 'h' | 'min';
}

/** 30 → 30 min, 60 → 1 h, 90 → 1½ h, 100 → 100 min. */
export function durationLabel(minutes: number): DurationLabel {
  if (minutes >= 60 && minutes % 30 === 0) {
    const whole = Math.floor(minutes / 60);
    return { value: minutes % 60 ? `${whole}½` : String(whole), unit: 'h' };
  }
  return { value: String(minutes), unit: 'min' };
}

/** Seconds left until `endsAt` (ISO time); 0 when over or not set. */
export function remainingSeconds(endsAt: string | null | undefined, now: number): number {
  if (!endsAt) return 0;
  const end = Date.parse(endsAt);
  return Number.isFinite(end) ? Math.max(0, Math.ceil((end - now) / 1000)) : 0;
}

/** Whether `startsAt` (ISO time) is reached; false when not set. */
export function started(startsAt: string | null | undefined, now: number): boolean {
  if (!startsAt) return false;
  const start = Date.parse(startsAt);
  return Number.isFinite(start) && start <= now;
}

/**
 * Whether a climate entity is heating or cooling right now, whoever asked for it.
 * `hvac_action` decides when the entity reports it: a thermostat following its
 * own schedule is never in the state `off`, so its state says nothing.
 */
export function working(state: string | undefined, hvacAction: unknown): boolean {
  if (typeof hvacAction === 'string') return hvacAction !== 'off' && hvacAction !== 'idle';
  return state !== undefined && !['off', 'unavailable', 'unknown'].includes(state);
}

export interface TemperatureRange {
  min: number;
  max: number;
  step: number;
  fallback: number;
}

/**
 * What can be chosen on the card in the unit Home Assistant uses, as in `temperature.py`.
 * `step` is the device's own (the sensor's `temperature_step`); it replaces the unit's.
 */
export function temperatureRange(unit: string | undefined, step?: unknown): TemperatureRange {
  const range =
    unit === '°F'
      ? { min: 41, max: 95, step: 1, fallback: 70 }
      : { min: 5, max: 35, step: 0.5, fallback: 21 };
  const own = Number(step);
  return Number.isFinite(own) && own > 0 ? { ...range, step: own } : range;
}

/** `value` moved by `steps` steps of the range, on its grid, kept inside it. */
export function stepTemperature(value: number, steps: number, range: TemperatureRange): number {
  const base = Number.isFinite(value) ? value : range.fallback;
  // Rounded to the step's decimals: 207 × 0.1 is 20.700000000000003.
  const decimals = (String(range.step).split('.')[1] ?? '').length;
  const next = Number((Math.round(base / range.step + steps) * range.step).toFixed(decimals));
  return Math.min(range.max, Math.max(range.min, next));
}

/** 3725 → "1:02:05", 125 → "2:05". */
export function formatRemaining(seconds: number): string {
  const pad = (value: number) => String(value).padStart(2, '0');
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const rest = seconds % 60;
  return hours ? `${hours}:${pad(minutes)}:${pad(rest)}` : `${minutes}:${pad(rest)}`;
}

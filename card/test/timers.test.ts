import assert from 'node:assert/strict';
import { test } from 'node:test';

import {
  DEFAULT_DURATIONS,
  durationLabel,
  durations,
  formatRemaining,
  parseDurations,
  remainingSeconds,
  started,
  stepTemperature,
  temperatureRange,
  turn,
  working,
  twice,
} from '../src/timers.ts';

test('with nothing configured the card offers 30 min, 1, 2, 3 and 4 h', () => {
  assert.deepEqual(durations(undefined), [30, 60, 120, 180, 240]);
  assert.deepEqual(durations([]), DEFAULT_DURATIONS);
  assert.deepEqual(durations('60'), DEFAULT_DURATIONS);
});

test('configured durations are kept valid, unique and ascending', () => {
  assert.deepEqual(durations([120, '30', 30, 0, -5, 'x', 5000, 45.4]), [30, 45, 120]);
});

test('durations typed in the editor are split on commas and spaces', () => {
  assert.deepEqual(parseDurations('30, 60 120;240'), [30, 60, 120, 240]);
  assert.deepEqual(parseDurations(''), DEFAULT_DURATIONS);
});

test('the ring is coloured as far as an hour hand travels in that time', () => {
  assert.equal(turn(30), 1 / 24);
  assert.equal(turn(60), 1 / 12);
  assert.equal(turn(180), 0.25);
  assert.equal(turn(240), 1 / 3);
  assert.equal(turn(720), 1);
  assert.equal(turn(1440), 1);
});

test('only more than 12 hours gets the second ring', () => {
  assert.equal(twice(720), false);
  assert.equal(twice(721), true);
});

test('labels use hours from one hour up, minutes otherwise', () => {
  assert.deepEqual(durationLabel(30), { value: '30', unit: 'min' });
  assert.deepEqual(durationLabel(60), { value: '1', unit: 'h' });
  assert.deepEqual(durationLabel(90), { value: '1½', unit: 'h' });
  assert.deepEqual(durationLabel(240), { value: '4', unit: 'h' });
  assert.deepEqual(durationLabel(100), { value: '100', unit: 'min' });
});

test('remaining time counts down to zero and never below', () => {
  const now = Date.parse('2026-12-06T12:00:00Z');
  assert.equal(remainingSeconds('2026-12-06T13:00:00+00:00', now), 3600);
  assert.equal(remainingSeconds('2026-12-06T12:00:00.400Z', now), 1);
  assert.equal(remainingSeconds('2026-12-06T11:00:00Z', now), 0);
  assert.equal(remainingSeconds(null, now), 0);
  assert.equal(remainingSeconds('nonsense', now), 0);
});

test('an event has started from its start time on, never without one', () => {
  const now = Date.parse('2026-12-07T13:00:00Z');
  assert.equal(started('2026-12-07T13:00:01Z', now), false);
  assert.equal(started('2026-12-07T13:00:00Z', now), true);
  assert.equal(started('2026-12-07T12:00:00Z', now), true);
  assert.equal(started(null, now), false);
  assert.equal(started(undefined, now), false);
  assert.equal(started('soon', now), false);
});

test('remaining time shows hours only when there are any', () => {
  assert.equal(formatRemaining(3725), '1:02:05');
  assert.equal(formatRemaining(125), '2:05');
  assert.equal(formatRemaining(0), '0:00');
});

test('a climate entity works when its action says so', () => {
  assert.equal(working('auto', 'heating'), true);
  assert.equal(working('cool', 'cooling'), true);
  assert.equal(working('auto', 'idle'), false);
  assert.equal(working('heat', 'off'), false);
});

test('without an action, a climate entity works unless it is off or unreachable', () => {
  assert.equal(working('cool', undefined), true);
  assert.equal(working('off', undefined), false);
  assert.equal(working('unavailable', undefined), false);
  assert.equal(working('unknown', null), false);
  assert.equal(working(undefined, undefined), false);
});

test('a chosen temperature moves in half degrees and stays in range', () => {
  const celsius = temperatureRange('°C');
  assert.equal(stepTemperature(21, 1, celsius), 21.5);
  assert.equal(stepTemperature(21, -1, celsius), 20.5);
  assert.equal(stepTemperature(21.3, 0, celsius), 21.5);
  assert.equal(stepTemperature(21.2, 1, celsius), 21.5);
  assert.equal(stepTemperature(35, 1, celsius), 35);
  assert.equal(stepTemperature(5, -1, celsius), 5);
  assert.equal(stepTemperature(NaN, 0, celsius), 21);
});

test('on Fahrenheit a chosen temperature moves in whole degrees, in a Fahrenheit range', () => {
  const fahrenheit = temperatureRange('°F');
  assert.equal(stepTemperature(70, 1, fahrenheit), 71);
  assert.equal(stepTemperature(69.8, 0, fahrenheit), 70);
  assert.equal(stepTemperature(95, 1, fahrenheit), 95);
  assert.equal(stepTemperature(41, -1, fahrenheit), 41);
  assert.equal(stepTemperature(NaN, 0, fahrenheit), 70);
});

test('a device with a step of a tenth moves in tenths, without float noise', () => {
  const tenths = temperatureRange('°C', 0.1);
  assert.equal(stepTemperature(20.6, 0, tenths), 20.6);
  assert.equal(stepTemperature(20.6, 1, tenths), 20.7);
  assert.equal(stepTemperature(20.7, 1, tenths), 20.8);
  assert.equal(stepTemperature(20.1, -1, tenths), 20);
  assert.equal(stepTemperature(35, 1, tenths), 35);
  assert.equal(stepTemperature(5, -1, tenths), 5);
});

test('a missing or invalid device step falls back to the unit default', () => {
  for (const step of [undefined, null, 0, -1, 'x', NaN]) {
    assert.deepEqual(temperatureRange('°C', step), temperatureRange('°C'));
  }
  assert.equal(temperatureRange('°F', 0.5).step, 0.5);
});

test('without a unit the card counts in Celsius', () => {
  assert.deepEqual(temperatureRange(undefined), temperatureRange('°C'));
});

import test from 'node:test'
import assert from 'node:assert/strict'
import { MIDNIGHT, remaining } from '../src/clock.js'

test('Bangkok midnight is 17:00 UTC on New Year’s Eve', () => {
  assert.equal(MIDNIGHT, Date.UTC(2026, 11, 31, 17))
})

test('rounds partial seconds up and clamps at midnight', () => {
  for (const [ms, expected] of [
    [1001, '02'], [1000, '01'], [999, '01'], [1, '01'], [0, '00'], [-1, '00'],
  ]) assert.deepEqual(remaining(MIDNIGHT - ms), ['00','00', expected])
})

test('total hours, minutes, leading zeros and long durations', () => {
  for (const [s, expected] of [
    [60, '00 01 00'], [3600, '01 00 00'], [86399, '23 59 59'],
    [86400, '24 00 00'], [90061, '25 01 01'], [8640001, '2400 00 01'],
    [-86400001, '00 00 00'],
  ]) assert.equal(remaining(MIDNIGHT - s * 1000).join(' '), expected)
})

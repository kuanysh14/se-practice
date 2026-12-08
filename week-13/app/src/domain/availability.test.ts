import { describe, expect, it } from 'vitest';
import { checkAvailability, type Booking, type ReasonCode } from './availability';
import { BOOKINGS, DEFAULT_NOW } from './fixtures';

// Mutable copy, so T8 can detect mutation (frozen fixtures would hide intent).
const bookings: Booking[] = BOOKINGS.map((b) => ({ ...b }));
const snapshot = structuredClone(bookings);

const check = (start: string, durationMinutes: number, roomBlocked = false) =>
  checkAvailability({ start, durationMinutes, roomBlocked, now: DEFAULT_NOW, bookings });

describe('contract tests', () => {
  const cases: [string, string, number, boolean, ReasonCode][] = [
    ['T1', '11:30', 60, false, 'available'],
    ['T2', '10:30', 60, false, 'overlap'],
    ['T3', '11:30', 60, true, 'room_blocked'],
    ['T4', '11:30', 0, false, 'invalid_time'],
    ['T5', '11:30', 121, false, 'too_long'],
    ['T6', '08:00', 30, false, 'past_time'],
    ['T7', '13:00', 60, false, 'available'],
  ];

  it.each(cases)('%s: %s for %i min, blocked=%s -> %s', (_id, start, duration, blocked, code) => {
    const r = check(start, duration, blocked);
    expect(r.reasonCode).toBe(code);
    expect(r.isAvailable).toBe(code === 'available');
    expect(r.message).not.toBe('');
  });

  it('T8: bookings unchanged after T1–T7', () => {
    for (const [, start, duration, blocked] of cases) check(start, duration, blocked);
    expect(bookings).toEqual(snapshot);
  });
});

describe('additional boundary tests', () => {
  it.each<[string, number, boolean, ReasonCode]>([
    ['09:00', 30, false, 'past_time'], // start == now
    ['09:01', 30, false, 'available'],
    ['11:00', 120, false, 'available'], // touches B1, max duration
    ['23:00', 60, false, 'available'], // ends exactly 24:00
    ['23:00', 61, false, 'invalid_time'],
    ['11:30', -5, false, 'invalid_time'],
    ['11:30', 1.5, false, 'invalid_time'],
    ['11:30', Number.NaN, false, 'invalid_time'],
    ['25:00', 30, false, 'invalid_time'],
    ['9:30', 30, false, 'invalid_time'],
    ['08:00', 0, true, 'invalid_time'], // order: 1 before 2
    ['08:00', 121, true, 'past_time'], // order: 2 before 3
    ['11:30', 121, true, 'too_long'], // order: 3 before 4
    ['10:30', 60, true, 'room_blocked'], // order: 4 before 5
  ])('%s for %d min, blocked=%s -> %s', (start, duration, blocked, code) => {
    expect(check(start, duration, blocked).reasonCode).toBe(code);
  });

  it('rejects a malformed current time', () => {
    const r = checkAvailability({ start: '11:30', durationMinutes: 60, now: '', bookings });
    expect(r.reasonCode).toBe('invalid_time');
  });

  it('C3: 121 minutes returns too_long with limit (120), entered value (121), and guidance', () => {
    const r = check('11:30', 121, false);
    expect(r.isAvailable).toBe(false);
    expect(r.reasonCode).toBe('too_long');
    expect(r.message).toContain('120');
    expect(r.message).toContain('121');
  });

});

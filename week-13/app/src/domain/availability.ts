// Pure booking rules: no React, no clock, no mutation.

export type ReasonCode =
  | 'invalid_time'
  | 'past_time'
  | 'too_long'
  | 'room_blocked'
  | 'overlap'
  | 'available';

export interface Booking {
  readonly id: string;
  readonly start: string; // "HH:MM"
  readonly end: string; // "HH:MM"
}

export interface AvailabilityInput {
  start: string;
  durationMinutes: number;
  roomBlocked?: boolean;
  now: string;
  bookings: readonly Booking[];
}

export interface AvailabilityResult {
  isAvailable: boolean;
  reasonCode: ReasonCode;
  message: string;
}

export const MAX_DURATION_MINUTES = 120;
const DAY_END_MINUTES = 24 * 60;

const MESSAGES: Record<ReasonCode, string> = {
  invalid_time: 'Enter a valid start time and a whole, positive duration ending by 24:00.',
  past_time: 'The start time must be later than the current time.',
  too_long: `A booking cannot be longer than ${MAX_DURATION_MINUTES} minutes.`,
  room_blocked: 'The room is blocked.',
  overlap: 'The requested time overlaps an existing booking.',
  available: 'The room is available.',
};

/** Minutes since midnight, or null if not "HH:MM" within 00:00–24:00. */
export function parseTime(value: string): number | null {
  const match = /^(\d{2}):(\d{2})$/.exec(value);
  if (!match) return null;
  const hours = Number(match[1]);
  const minutes = Number(match[2]);
  if (minutes > 59) return null;
  const total = hours * 60 + minutes;
  return total <= DAY_END_MINUTES ? total : null;
}

function result(reasonCode: ReasonCode): AvailabilityResult {
  return {
    isAvailable: reasonCode === 'available',
    reasonCode,
    message: MESSAGES[reasonCode],
  };
}

export function checkAvailability({
  start,
  durationMinutes,
  roomBlocked = false,
  now,
  bookings,
}: AvailabilityInput): AvailabilityResult {
  const startMin = parseTime(start);
  const nowMin = parseTime(now);

  // 1. invalid_time (unparseable strings are treated the same way)
  if (
    startMin === null ||
    nowMin === null ||
    !Number.isInteger(durationMinutes) ||
    durationMinutes <= 0 ||
    startMin + durationMinutes > DAY_END_MINUTES
  ) {
    return result('invalid_time');
  }
  const endMin = startMin + durationMinutes;

  // 2. past_time
  if (startMin <= nowMin) return result('past_time');

  // 3. too_long
  if (durationMinutes > MAX_DURATION_MINUTES) {
  return {
    isAvailable: false,
    reasonCode: 'too_long',
    message: `Bookings are limited to ${MAX_DURATION_MINUTES} minutes (you entered ${durationMinutes} minutes). Please choose a duration of ${MAX_DURATION_MINUTES} minutes or less.`,
  };
}

  // 4. room_blocked
  if (roomBlocked) return result('room_blocked');

  // 5. overlap (half-open intervals: touching is allowed)
  const overlaps = bookings.some((b) => {
    const bStart = parseTime(b.start);
    const bEnd = parseTime(b.end);
    if (bStart === null || bEnd === null || bStart >= bEnd) {
      throw new Error(`Malformed booking: ${b.id}`);
    }
    return startMin < bEnd && endMin > bStart;
  });
  if (overlaps) return result('overlap');

  // 6. available
  return result('available');
}

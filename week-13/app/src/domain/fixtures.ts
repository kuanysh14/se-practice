import type { Booking } from './availability';

// Fictional data.
export const ROOM_NAME = 'A-101';
export const DEFAULT_NOW = '09:00';
export const BOOKINGS: readonly Booking[] = Object.freeze([
  Object.freeze({ id: 'B1', start: '10:00', end: '11:00' }),
  Object.freeze({ id: 'B2', start: '14:00', end: '15:00' }),
]);

import { useState, type FormEvent } from 'react';
import { checkAvailability, type AvailabilityResult } from '../domain/availability';
import { BOOKINGS, DEFAULT_NOW, ROOM_NAME } from '../domain/fixtures';

export function AvailabilityForm() {
  const [now, setNow] = useState(DEFAULT_NOW);
  const [start, setStart] = useState('11:30');
  const [duration, setDuration] = useState('60');
  const [roomBlocked, setRoomBlocked] = useState(false);
  const [result, setResult] = useState<AvailabilityResult | null>(null);

  function submit(event: FormEvent) {
    event.preventDefault();
    setResult(
      checkAvailability({
        start,
        now,
        roomBlocked,
        durationMinutes: duration.trim() === '' ? Number.NaN : Number(duration),
        bookings: BOOKINGS,
      }),
    );
  }

  // Any edit clears the old result so it never describes different inputs.
  return (
    <main>
      <h1>Room {ROOM_NAME}</h1>
      <ul>
        {BOOKINGS.map((b) => (
          <li key={b.id}>
            {b.id}: {b.start}–{b.end}
          </li>
        ))}
      </ul>
      <form onSubmit={submit} onChange={() => setResult(null)} noValidate>
        <p>
          <label>
            Current time (HH:MM) <input value={now} onChange={(e) => setNow(e.target.value)} />
          </label>
        </p>
        <p>
          <label>
            Start (HH:MM) <input value={start} onChange={(e) => setStart(e.target.value)} />
          </label>
        </p>
        <p>
          <label>
            Duration (minutes){' '}
            <input inputMode="numeric" value={duration} onChange={(e) => setDuration(e.target.value)} />
          </label>
        </p>
        <p>
          <label>
            <input type="checkbox" checked={roomBlocked} onChange={(e) => setRoomBlocked(e.target.checked)} />{' '}
            Room blocked
          </label>
        </p>
        <button type="submit">Check availability</button>
      </form>
      <p role="status">{result && `${result.reasonCode}: ${result.message}`}</p>
    </main>
  );
}

# Smart Campus: availability check (fictional data)

## Run
Tested with Node 22.

    npm ci
    npm test
    npm run typecheck
    npm run dev

## Structure
- `src/domain/availability.ts`: pure, deterministic rules (current time is an input)
- `src/domain/fixtures.ts`: Room A-101, B1 10:00-11:00, B2 14:00-15:00, now 09:00
- `src/ui/AvailabilityForm.tsx`: presentation only

## Rule order (first match wins)
invalid_time, past_time, too_long, room_blocked, overlap, available

## Assumptions beyond the contract
- A `start` or `now` that is not "HH:MM" within 00:00-24:00 returns `invalid_time`.
- An omitted `roomBlocked` means `false`.
- A malformed stored booking throws, because no reason code describes bad data.
- Message wording is my own.

## Acceptance criteria
The text of the six acceptance criteria was not supplied with the contract.
Nothing here is traced to them; check them separately.

## Limitations
- Checks availability only: nothing is reserved or saved.
- No backend, authentication or concurrency control; two users could both see "available".
- One room and a single day: no dates, time zones, DST or bookings across midnight.
- No opening hours or minimum duration beyond the contract.
- "Current time" is typed in, not read from a clock.
- UI tests run in jsdom; the UI was not checked in a real browser. Accessibility was not audited.

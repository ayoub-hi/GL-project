# Architecture Decision Records

## 1. Data model and concurrency
**Problem:** two bookings or two "call next" clicks can happen at the same moment.

**Considered:** checking only in Python; a lock in application memory; database locking and constraints.

**Decision:** one `tickets` table with a `status` column. Every queue change locks the
consultation day row (`SELECT ... FOR UPDATE`). Unique constraints back this up: ticket
number per day, one patient called or in consultation per day, one active ticket per
patient per day.

**Why:** a memory lock fails with several server processes. The database is the only
shared point. **Cost:** changes to the same day run one after another, which is fine for
one practice. SQLite ignores row locks, so it is for local development and tests only.

## 2. External data, estimation and performance
**Data:** specialties and durations come from `data/motifs.csv`. The import trims spaces,
fixes capitalisation, rejects invalid or duplicate lines with a reason, and can run twice.
The QR code is generated in the browser, so there is no external API that can fail.

**Estimates:** computed by a pure function (`services/queue.py`). Reads compute them live
so a late consultation shows up without any scheduled job. They are also stored after each
change.

**Real time:** polling every 10 seconds instead of WebSockets: simpler and tolerant of a
sleeping free server. **Cost:** up to 10 seconds of delay.

**Performance:** indexes on foreign keys and `(day_id, status)`; `joinedload` avoids N+1
queries on the queue.

## 3. Security and free hosting
**Access control:** JWT with expiry, bcrypt password hashes, roles checked on the server.
Patients only see their own tickets; a doctor only manages their own days; the secretary
manages all. Public registration creates patients only.

**Considered:** server sessions (need shared storage); JWT (stateless). The token is kept
in `localStorage`: simple across two domains, but readable by injected scripts, so no raw
HTML is ever rendered.

**Free hosting:** Neon for persistent PostgreSQL, `/health` for Render, a "server is
waking up" message for cold starts, migrations applied at startup, CORS limited to the
frontend URL.

**Known limits:** no login rate limiting and no password reset.

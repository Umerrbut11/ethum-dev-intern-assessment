# ethum-dev-intern-assessment

ETHUM Dev Intern assessment. Python 3, tests with pytest.
Each task is in its own folder. See `NOTES.md` for how the work was done.

## Quick demo

Run from the repo root (in **cmd**; in Windows PowerShell 5.1 use `;` instead of `&&`):

```
python task1/hidden_word.py
python task2/rate_limiter.py
cd task3 && python pipeline.py contacts.csv && cd ..
cd task4 && python -m uvicorn main:app --port 8001 && cd ..
python -m pytest
```

For Task 4, while the server runs, in a 2nd window from the repo root (Windows):
`cd task4 && demo.bat && cd ..`

## Setup

Requires Python 3.10+.

```
pip install -r task4/requirements.txt
```

## Task 1 - Hidden word (`task1/`)

`solution(rules)` takes rules like `"P>E"` (P is right before E) and returns
the hidden word, or `"IMPOSSIBLE"`.

Approach: build next/previous letter maps, start from the only letter with no previous letter, and walk forward; any letter with two next/previous letters, a loop, or a leftover letter means IMPOSSIBLE. O(n).

Run the tests:

```
python -m pytest task1
```

Use it yourself:

```
cd task1
python -c "from hidden_word import solution; print(solution(['P>E', 'E>R', 'R>U']))"
```

## Task 2 - Rate limiter (`task2/`)

`rejected(timestamps, N, W)` returns the indices of requests that go over the limit
of N accepted requests per W seconds. `rejected_per_client(requests, N, W)` does the
same with a separate limit for each client.

Approach: keep a deque of accepted timestamps per client; drop times older than t-W, accept if fewer than N remain. Each timestamp is added and removed at most once, so O(n).

Run the tests:

```
python -m pytest task2
```

Use it yourself:

```
cd task2
python -c "from rate_limiter import rejected; print(rejected([1,1,1,2,3,4,5,6], 3, 3))"
```

**Across multiple servers:** each server keeps its own memory, so the deques must move
to a shared store like Redis. Keep one sorted set per client (`ZADD` the timestamp,
`ZREMRANGEBYSCORE` to drop old ones, `ZCARD` to count), and run those steps in one Lua
script or `MULTI` transaction so two servers can't both accept the last free slot.

## Task 3 - Contact data pipeline (`task3/`)

`pipeline.py` cleans `contacts.csv`: trims spaces, lowercases emails, puts names in
Title Case, rejects rows with a missing/invalid email or date, and merges duplicates by
email (newest row wins, empty fields filled from older rows). It writes `clean.csv` and
`rejected.csv` to the current folder.

Run it:

```
cd task3
python pipeline.py contacts.csv
```

Run the tests:

```
python -m pytest task3
```

**For a 5 GB file:** it already reads one row at a time, and only keeps an email -> row
dict in memory, which is fine while the number of unique emails fits in RAM. If it
doesn't, put each row into SQLite (email as the primary key, merging on conflict), or
external-sort the file by email so duplicates sit next to each other and can be merged
and written out while streaming.

## Task 4 - Webhook ingestion service (`task4/`)

A FastAPI app that stores incoming events in SQLite (`events.db`) and forwards them in
the background to `https://httpbin.org/status/200,500,503` (which randomly answers 200,
500 or 503). Failed sends are retried with exponential backoff + jitter, up to 5 attempts.

- `POST /events` - body `{"id": "...", "type": "...", "payload": {...}}`. Answers 202 at
  once (forwarding happens later), or 200 with `"duplicate": true` if the id was seen
  before. A bad body gets a 422 with details.
- `GET /events/{id}` - the event with `status`, `attempts`, `last_error` (404 if unknown).
- `GET /stats` - counts of `pending`, `delivered`, `failed`.

Install and run:

```
cd task4
pip install -r requirements.txt
python -m uvicorn main:app --port 8001
```

8001 is used so it doesn't clash with other apps on 8000; any free port works.

The server window prints one line per delivery attempt, e.g.
`evt_123 attempt 1/5 -> HTTP 500, retry in 1.6s`, so you can watch retries happen.

In a second window, `demo.bat` runs the whole demo (Windows only). Or run the commands
yourself (`event.json` is in `task4/`; on Mac/Linux type `curl` instead of `curl.exe`):

```
cd task4
curl.exe -i -X POST http://127.0.0.1:8001/events -H "Content-Type: application/json" --data "@event.json"
curl.exe -i -X POST http://127.0.0.1:8001/events -H "Content-Type: application/json" --data "@event.json"
curl.exe http://127.0.0.1:8001/events/evt_123
curl.exe http://127.0.0.1:8001/stats
```

The first POST answers `202 {"id":"evt_123","duplicate":false}`, the second (duplicate)
`200 {"id":"evt_123","duplicate":true}`. Call `/events/evt_123` again after a few seconds
to see `status` and `attempts` change.

Run the tests (no real HTTP calls; the sender is mocked):

```
python -m pytest task4
```

**3 things I'd change before production:**
1. Use Postgres and a real queue (or several workers that claim rows with
   `SELECT ... FOR UPDATE SKIP LOCKED`) instead of SQLite and one in-process thread, so
   it scales past one server and an event is never sent twice at the same time.
2. Security: check a signature (HMAC) on incoming webhooks, use HTTPS, and limit body size
   and request rate.
3. Operations: settings (target URL, retries) from environment variables, structured logs
   and metrics/alerts, and a way to look at and replay `failed` events.

# ethum-dev-intern-assessment

ETHUM Dev Intern assessment. Python 3, tests with pytest.
Each task is in its own folder. See `NOTES.md` for how the work was done.

## Setup

```
pip install pytest
```

## Task 1 - Hidden word (`task1/`)

`solution(rules)` takes rules like `"P>E"` (P is right before E) and returns
the hidden word, or `"IMPOSSIBLE"`.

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

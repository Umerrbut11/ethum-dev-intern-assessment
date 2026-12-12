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

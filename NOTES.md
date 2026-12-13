# Notes

A log of how this assessment was done with an AI assistant (Claude Code):
my prompts, places where I corrected the assistant, and bugs we hit.

## How I used AI

- Tools: VS Code + Claude Code.
- The AI wrote the code and tests from my prompts.
- I set the rules, reviewed each step, ran the tests, and tested broken inputs.
- I corrected its mistakes (see Corrections and Bugs below).

## Prompts

### Prompt 1 - setup rules
> We're doing a job assessment for ETHUM (Dev Intern). Rules:
> - Python 3 only. pytest for tests. Task 4 uses FastAPI + SQLite.
> - One folder per task: task1/ to task4/, plus a root README.md explaining how to run each.
> - Work in small steps and make a git commit after each step with a clear message. Never one giant commit.
> - I must understand every line: after each step, explain the code to me in simple English, including time complexity.
> - Keep a file NOTES.md where you log: my prompts, any place I corrected you, and any bug we hit and how we found it.
> - Don't add libraries we don't need. No API keys in the repo.
> Wait for my task description before writing code.

### Prompt 2 - style rules
> IMPORTANT style rules for every task:
> - Keep the code SHORT and SIMPLE, like a student would write. No classes unless really needed, no clever tricks, no extra features.
> - Do only what the assessment asks, nothing more.
> - Use plain variable names and add a short comment on each important line.
> - Prefer one small file per task (plus a test file).
> - After each step, explain the code to me in very simple English.
> Python 3 + pytest. Task 4 uses FastAPI + SQLite. One folder per task (task1/ to task4/), a root README.md, small git commits after each step, and a NOTES.md logging my prompts, corrections and bugs.
> Wait for my task description before writing code.

### Prompt 3 - Task 1
> Task 1 (task1/): Write solution(rules). Each rule is a string like "P>E" meaning letter P is immediately followed by E in a hidden word. Every letter appears exactly once in the word, and every letter appears in at least one rule. Return the hidden word, or "IMPOSSIBLE" if the rules contradict each other or don't describe exactly one word.
> Examples: ["P>E","E>R","R>U"] -> "PERU", ["I>N","A>I","P>A","S>P"] -> "SPAIN", ["U>N","G>A","R>Y","H>U","N>G","A>R"] -> "HUNGARY", ["A>B","B>A"] -> "IMPOSSIBLE" (cycle), ["A>B","A>C"] -> "IMPOSSIBLE" (A has two successors), ["A>B","C>D"] -> "IMPOSSIBLE" (two separate words), ["A>B","A>B"] -> "AB" (duplicates allowed)
> Up to 26 letters, up to 10,000 rules. Must be O(n). Hidden test cases will be run, so handle edge cases (empty list, malformed rule, a letter with two predecessors). Write at least 8 pytest tests. Keep it short and simple. Commit tests and solution separately.

### Commands I ran - fix commit author
> git config user.name "Umer Butt"
> git config user.email "224769948+Umerrbut11@users.noreply.github.com"
> git rebase 46fcc8f --exec "git commit --amend --no-edit --author=\"Umer Butt <224769948+Umerrbut11@users.noreply.github.com>\""
> git push

### Prompt 5 - workflow rules
> From now on, for every step:
> 1. Make a small commit with a clear message, then immediately run git push. Never batch many changes into one push.
> 2. Whenever we hit ANY bug or mistake (failing test, wrong output, setup problem), log it in NOTES.md under "Bugs": what went wrong, how we found it, and how we fixed it. Commit and push that too.
> 3. Before saying a task is done, check it against every requirement of that task in the assessment and tell me which ones are met.
> First bug to log: git commits were made with author email "your@email.com" because git user.email was never set; found it by checking the commit log; fixed by setting user.email to my GitHub noreply address for all future commits; the first 4 commits keep the old email because they were already pushed.

Note: I first thought these commits were already pushed; checking showed they weren't, so all commits were fixed (see Bug 1).

### Prompt 6 - Task 2
> Task 2 (task2/): API rate limiter.
> Part A: rejected(timestamps, N, W). timestamps are seconds, sorted, non-decreasing. A request at time t is accepted if fewer than N requests were ACCEPTED in the window (t - W, t]. Otherwise it is rejected, and rejected requests do not count toward the limit. Return the indices of rejected requests.
> rejected([1,1,1,2,3,4,5,6], N=3, W=3) -> [3, 4]
> rejected([10,11,12,13,14,20], N=2, W=5) -> [2, 3, 4]
> Part B: rejected_per_client(requests, N, W) where requests is a list of (client_id, timestamp), sorted by timestamp. The limit applies per client.
> rejected_per_client([("a",1),("b",1),("a",2),("a",3),("b",3),("a",7)], N=2, W=5) -> [3]
> Up to 10^5 requests and 10^4 clients. Must be O(n) overall (no rescanning history per request) - use a deque of accepted timestamps per client. At least 6 pytest tests incl. edge cases (empty list, N=0, same timestamps, window edge exactly t-W). Keep it short and simple. Commit tests and solution separately. Also add 2-3 lines to README on how to make this work across multiple servers (e.g. shared Redis counter/sorted set per client).

### Prompt 7 - Task 3
> Task 3 (task3/): Messy contact data pipeline.
> First save this exactly as task3/contacts.csv: (the 10-row CSV now in `task3/contacts.csv`)
> Write a CLI: python pipeline.py contacts.csv that writes two files:
> - clean.csv with columns full_name, email, domain, company, updated_at
> - rejected.csv with columns id, reason, where reason is one of missing_email, invalid_email, invalid_date
> Rules:
> - Trim whitespace everywhere. Lowercase emails. Names in Title Case.
> - Reject rows with a missing or invalid email, or an invalid date (YYYY-MM-DD).
> - Deduplicate by email. When merging duplicates, the most recent row (by updated_at) wins field by field, but an empty field in the newer row is filled from the older row.
> - domain = the part of the email after the @.
> - Must not crash on a malformed row (wrong number of columns etc.): reject it and carry on.
> Expected result for this file: rejected = 2 invalid_email, 7 invalid_email, 9 invalid_date, 10 missing_email. clean = 3 rows: John Smith / john.smith@acme.com / Acme Inc / 2026-11-20; Ali Raza / ali.raza@initech.co / Initech LLC / 2026-12-01; Maria Lopez / maria@umbrella.org / Umbrella Corp / 2026-11-05.
> Use only the standard library (csv, re, datetime, sys). At least 6 pytest tests covering normalization, validation and merge logic. Keep it short and simple. Commit tests and code separately, push after each commit, log any bug in NOTES.md. Add to README how to run it and 2-3 lines on how the design would change for a 5 GB file (stream rows instead of loading all, keep only an email->row dict or use SQLite/external sort for dedup).

### Prompt 8 - Task 3 fixes
> Fix 2 problems in task3/pipeline.py (keep it short):
> 1. The assessment says reason must be ONE OF missing_email, invalid_email, invalid_date, but we output "malformed_row". Instead: if a row has fewer columns, pad it with empty strings; if it has more, keep only the first 5. Then validate it normally, so the reason is always one of the 3 allowed values.
> 2. A file containing a non-UTF-8 byte crashes with UnicodeDecodeError, but the pipeline must never crash. Open the file with errors="replace".
> Add a test for each (short row -> missing_email or invalid_date; a file with a bad byte doesn't crash). Log BOTH as bugs in NOTES.md: found by testing malformed input against the assessment's rules; how we fixed it. Commit + push after each fix.

### Prompt 9 - Task 4
> Task 4 (task4/): Webhook ingestion service. FastAPI + SQLite (use Python's built-in sqlite3, no ORM). Keep it short and simple, ideally main.py + test file + requirements.txt.
> Endpoints:
> - POST /events  body: {"id": "evt_123", "type": "lead.created", "payload": {...}}
> - GET /events/{id}  returns the event with status and attempt count (404 if unknown)
> - GET /stats  returns counts by status: pending, delivered, failed
> Requirements:
> - Validation: bad body -> clear 4xx error (Pydantic model: id and type non-empty strings, payload an object).
> - Idempotency: same id twice is stored only once and the response says it was a duplicate. Must also hold when two identical requests arrive at the same time -> rely on the id PRIMARY KEY + INSERT OR IGNORE, not a check-then-insert.
> - POST must return quickly (202) and must NOT wait for forwarding.
> - A background worker (started with the app) forwards accepted events to https://httpbin.org/status/200,500,503 using httpx.
> - On failure, retry with exponential backoff + jitter, up to 5 attempts, then mark failed. Store attempts and last_error in the table (also a next_attempt_at column).
> - If the service restarts, pending events must still get processed (the worker reads pending rows from the DB on startup).
> - Tests (pytest + FastAPI TestClient): at least one for idempotency (incl. two requests at the same time using threads) and one for the retry logic with the HTTP call mocked (always failing -> failed after 5 attempts; fail then succeed -> delivered). Make backoff delays tiny in tests.
> - README: how to install (pip install -r requirements.txt) and run (uvicorn), example commands for Windows (curl.exe) to send an event, send a duplicate, check /events/{id} and /stats, plus 3 things I'd change before production.
> Work in small steps: commit + push after each step, log any bug in NOTES.md. After it's done, run the server once and show me that an event goes from pending to delivered or failed with attempts counted.

### Prompt 10 - one-command demos
> Make every task runnable with ONE simple command, for the live demo. Keep it short:
> 1. task1/hidden_word.py and task2/rate_limiter.py: add an `if __name__ == "__main__":` block that prints the examples from the assessment with their results (e.g. ["P>E","E>R","R>U"] -> PERU).
> 2. task4: add demo.bat that sends the event twice, waits 5 seconds, then shows /events/evt_123 and /stats (server on port 8001).
> 3. Root README: a short "Quick demo" section at the top with just these commands:
>    python task1\hidden_word.py
>    python task2\rate_limiter.py
>    cd task3 && python pipeline.py contacts.csv
>    cd task4 && python -m uvicorn main:app --port 8001   (then in a 2nd window: task4\demo.bat)
>    python -m pytest
> Commit + push after each step.

### Prompt 11 - setup command
> In README Setup, replace "pip install pytest" with "pip install -r task4/requirements.txt" (it installs everything: pytest, fastapi, uvicorn, httpx). Commit + push.

### Prompt 12 - show retries in the server window
> In task4/main.py deliver(), print one short line per attempt, e.g. "evt_123 attempt 2/5 -> HTTP 500, retry in 2.4s" or "evt_123 attempt 3/5 -> delivered", so retries are visible in the server window. Commit + push.

### Prompt 13 - README fixes
> Fix the README (keep it short):
> 1. Quick demo: each line must return to the repo root, e.g. "cd task3 && python pipeline.py contacts.csv && cd .." so the lines can be run in order. Use forward slashes (task1/hidden_word.py) so it works on Windows, Mac and Linux.
> 2. Use port 8001 everywhere (Task 4 section and curl examples), matching demo.bat. Add one line: "8001 is used so it doesn't clash with other apps on 8000; any free port works."
> 3. In Task 4, add: "The server window prints one line per delivery attempt, e.g. 'evt_123 attempt 1/5 -> HTTP 500, retry in 1.6s', so you can watch retries happen." Also note demo.bat is for Windows; on Mac/Linux use the curl commands shown.
> 4. Add "Requires Python 3.10+" under Setup.
> Commit + push.

### Prompt 14 - doc fixes
> Small doc fixes in NOTES.md (a note under Prompt 5, rename "Prompt 4" to "Commands I ran", a "How I used AI" section,
> more Corrections for Prompts 11-13) and one "Approach" line each for Task 1 and Task 2 in the README. Commit + push.

## Corrections

- After Prompt 1, I added stricter style rules (Prompt 2): shorter, student-style code,
  no classes or extras, a comment on each important line.
- After Task 1, I corrected the commit author (see "Commands I ran") and asked for a push after every
  commit, bug logging, and a requirements check before finishing a task (Prompt 5).
- In Task 3, the assistant invented a 4th reject reason `malformed_row`; I told it to use
  only the 3 allowed reasons and also to handle non-UTF-8 bytes (Prompt 8).
- Reviewing the work found more problems that I had fixed:
  - the README setup didn't install FastAPI/uvicorn/httpx (Prompt 11);
  - retries weren't visible in the server window (Prompt 12);
  - the README demo commands failed when run in order and used two different ports (Prompt 13).

## Bugs

### Bug 1 - wrong commit author email
- **What went wrong:** the first 4 commits were made with author email `your@email.com`,
  because git `user.email` was never set to my real address.
- **How we found it:** by checking the commit log (`git log`).
- **How we fixed it:** set `user.email` to my GitHub noreply address
  (`224769948+Umerrbut11@users.noreply.github.com`), then rewrote the commits' author with
  `git rebase 46fcc8f --exec "git commit --amend --no-edit --author=..."`. The commits were
  not pushed yet, so a normal `git push` worked (no force push needed).

### Bug 2 - Task 3 rejected malformed rows with a reason that isn't allowed
- **What went wrong:** rows with the wrong number of columns were rejected with reason
  `malformed_row`, but the assessment says the reason must be one of `missing_email`,
  `invalid_email`, `invalid_date`.
- **How we found it:** by testing malformed input against the assessment's rules.
- **How we fixed it:** short rows are padded with empty strings and long rows are cut to
  5 columns, then the row is validated normally (e.g. a row with no email column gets
  `missing_email`, one with no date gets `invalid_date`). Test: `test_malformed_rows_do_not_crash`.

### Bug 3 - Task 3 crashed on a non-UTF-8 byte
- **What went wrong:** a file containing a byte that isn't valid UTF-8 (e.g. `\xe9` from a
  Latin-1 file) made `pipeline.py` crash with `UnicodeDecodeError`, but the pipeline must
  never crash.
- **How we found it:** by testing malformed input against the assessment's rules; the new
  test `test_bad_byte_does_not_crash` failed with `UnicodeDecodeError` before the fix.
- **How we fixed it:** open the file with `errors="replace"`, so a bad byte becomes the
  replacement character `�` and the row is processed normally.

### Bug 4 - Task 4 demo server could not start on port 8000
- **What went wrong:** `uvicorn main:app --port 8000` exited with
  `[Errno 10048] error while attempting to bind on address ('127.0.0.1', 8000)`, and the
  `curl.exe` calls got `404` answers from a different program that was already using port 8000.
- **How we found it:** while running the live demo the 404 replies looked nothing like our
  API, so we read the uvicorn log and checked `netstat -ano`, which showed another process
  listening on port 8000.
- **How we fixed it:** ran the demo on `--port 8001` (we left the other program alone) and
  added a note to the README to pick another port if 8000 is busy.

### Bug 5 - demo.bat did not wait 5 seconds
- **What went wrong:** `timeout /t 5 /nobreak >nul` in `task4/demo.bat` printed
  `ERROR: Input redirection is not supported` and returned at once, so the event was still
  `pending` with 0 attempts when the script showed it.
- **How we found it:** by running `demo.bat` from a non-interactive shell (no console
  window) and reading its output.
- **How we fixed it:** replaced it with `ping -n 6 127.0.0.1 >nul`, which waits about
  5 seconds in any window. Also saved the file with Windows (CRLF) line endings.

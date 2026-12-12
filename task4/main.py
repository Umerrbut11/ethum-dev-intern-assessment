import json
import random
import sqlite3
import threading
import time
from contextlib import asynccontextmanager, contextmanager

import httpx
from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

DB_PATH = "events.db"
TARGET_URL = "https://httpbin.org/status/200,500,503"  # randomly answers 200, 500 or 503
MAX_ATTEMPTS = 5
BASE_DELAY = 1.0     # seconds; retries wait about 1, 2, 4, 8 seconds (+ jitter)
POLL_SECONDS = 0.5   # how often the worker looks for events to send


class Event(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, strict=True)  # "  " -> "" -> rejected
    id: str = Field(min_length=1)
    type: str = Field(min_length=1)
    payload: dict


# --- database ---

@contextmanager
def connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)  # wait (don't fail) if another thread is writing
    conn.row_factory = sqlite3.Row  # rows act like dicts
    try:
        with conn:      # commit at the end (or roll back on error)
            yield conn
    finally:
        conn.close()    # always close the connection


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                payload TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                attempts INTEGER NOT NULL DEFAULT 0,
                last_error TEXT,
                next_attempt_at REAL NOT NULL
            )""")


def save_event(event):
    # INSERT OR IGNORE + PRIMARY KEY: the database itself refuses a second copy,
    # even if two requests arrive at the same moment. Returns True if it was new.
    with connect() as conn:
        cursor = conn.execute(
            "INSERT OR IGNORE INTO events (id, type, payload, next_attempt_at) VALUES (?, ?, ?, ?)",
            (event.id, event.type, json.dumps(event.payload), time.time()))
        return cursor.rowcount == 1


def get_event(event_id):
    with connect() as conn:
        row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if row is None:
        return None
    event = dict(row)
    event["payload"] = json.loads(event["payload"])
    return event


# --- forwarding worker ---

def send(event):
    return httpx.post(TARGET_URL, json=event, timeout=10)


def backoff(attempts):
    # exponential: 1, 2, 4, 8... times BASE_DELAY, plus random jitter so retries don't all line up
    return BASE_DELAY * 2 ** (attempts - 1) + random.uniform(0, BASE_DELAY)


def deliver(event):
    attempts = event["attempts"] + 1
    error = None
    try:
        response = send({"id": event["id"], "type": event["type"], "payload": event["payload"]})
        if not 200 <= response.status_code < 300:
            error = f"HTTP {response.status_code}"
    except httpx.HTTPError as e:  # timeout, no network, ...
        error = f"{type(e).__name__}: {e}"

    tag = f"{event['id']} attempt {attempts}/{MAX_ATTEMPTS} ->"
    if error is None:
        status, next_at = "delivered", None
        print(tag, "delivered")
    elif attempts >= MAX_ATTEMPTS:
        status, next_at = "failed", None
        print(tag, error + ", giving up")
    else:
        wait = backoff(attempts)
        status, next_at = "pending", time.time() + wait
        print(tag, f"{error}, retry in {wait:.1f}s")

    with connect() as conn:
        conn.execute(
            "UPDATE events SET status = ?, attempts = ?, last_error = ?,"
            " next_attempt_at = COALESCE(?, next_attempt_at) WHERE id = ?",
            (status, attempts, error, next_at, event["id"]))


def process_due_events():
    # pending events whose retry time has come (after a restart this finds old ones too)
    with connect() as conn:
        rows = conn.execute(
            "SELECT id FROM events WHERE status = 'pending' AND next_attempt_at <= ?"
            " ORDER BY next_attempt_at LIMIT 10", (time.time(),)).fetchall()
    for row in rows:
        deliver(get_event(row["id"]))


def worker(stop):
    while not stop.is_set():
        try:
            process_due_events()
        except Exception as e:  # never let one bad event kill the worker
            print("worker error:", e)
        stop.wait(POLL_SECONDS)


@asynccontextmanager
async def lifespan(app):
    init_db()
    stop = threading.Event()
    thread = threading.Thread(target=worker, args=(stop,), daemon=True)
    thread.start()  # the worker runs next to the API and starts with the app
    yield
    stop.set()
    thread.join(timeout=15)


app = FastAPI(lifespan=lifespan)


# --- endpoints ---

@app.post("/events", status_code=202)
def post_event(event: Event, response: Response):
    is_new = save_event(event)  # only saves; forwarding happens later in the worker
    if not is_new:
        response.status_code = 200
    return {"id": event.id, "duplicate": not is_new}


@app.get("/events/{event_id}")
def read_event(event_id: str):
    event = get_event(event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="event not found")
    return event


@app.get("/stats")
def stats():
    counts = {"pending": 0, "delivered": 0, "failed": 0}
    with connect() as conn:
        for row in conn.execute("SELECT status, COUNT(*) AS n FROM events GROUP BY status"):
            counts[row["status"]] = row["n"]
    return counts

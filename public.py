"""What changes when the Atlas is deployed for testers (ATLAS_PUBLIC=1).

- Limits: every uncached question costs an LLM call and an embedding call, so
  /api/ask is rate-limited per visitor and capped per day across everyone.
  Counters live in memory, per instance: with Cloud Run's --max-instances=N the
  effective caps are up to N times these. Good enough for a feedback round; use
  a shared store (Redis, Firestore counters) if this ever needs to be exact.
- Answer cache: identical questions (same scope and lens) are answered once and
  replayed, free and outside the limits.
- Feedback: Firestore collection `atlas_feedback` when FEEDBACK_STORE=firestore,
  else feedback/feedback.jsonl (gitignored) for local runs. `feedback.py` reads
  either. No IP addresses are stored.
- Questions: one record per answered question, for `questions.py` (what people
  ask, and what the talks don't cover). Same store, collection `atlas_questions`,
  or feedback/questions.jsonl. No IP address or visitor id; Firestore deletes
  them after QUESTION_DAYS through a TTL policy on `expire_at` (deploy/setup.sh).
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import os
import pathlib
import threading
import time

from fastapi import Request

PUBLIC = os.environ.get("ATLAS_PUBLIC", "").strip().lower() in ("1", "true", "yes")
ROOT = pathlib.Path(__file__).parent
FEEDBACK_FILE = pathlib.Path(os.environ.get("FEEDBACK_FILE") or ROOT / "feedback" / "feedback.jsonl")
FEEDBACK_COLLECTION = "atlas_feedback"
QUESTIONS_FILE = pathlib.Path(os.environ.get("QUESTIONS_FILE") or ROOT / "feedback" / "questions.jsonl")
QUESTIONS_COLLECTION = "atlas_questions"
QUESTION_DAYS = 90
QUESTION_SOURCES = ("typed", "starter", "suggested", "followup", "link")


def client_ip(request: Request) -> str:
    """The visitor's address. Behind Cloud Run, Google's front end appends the
    address it saw to X-Forwarded-For, so the LAST entry is the one a client
    can't forge (earlier entries are whatever the client sent)."""
    fwd = request.headers.get("x-forwarded-for")
    if PUBLIC and fwd:
        return fwd.split(",")[-1].strip()
    return request.client.host if request.client else "unknown"


class Limiter:
    """Sliding hourly window per visitor plus a fixed daily cap for everyone.
    check() records the call when it allows it and returns None, else a reason."""

    def __init__(self, per_hour: int, per_day: int, what: str):
        self.per_hour, self.per_day, self.what = per_hour, per_day, what
        self.hits: dict[str, collections.deque] = collections.defaultdict(collections.deque)
        self.day, self.day_count = None, 0
        self.lock = threading.Lock()

    def check(self, who: str) -> str | None:
        now, today = time.time(), dt.datetime.now(dt.timezone.utc).date()
        with self.lock:
            if today != self.day:
                self.day, self.day_count = today, 0
                self.hits.clear()                  # also bounds memory
            if self.day_count >= self.per_day:
                return (f"The Atlas has reached today's limit of {self.per_day} {self.what}. "
                        "It resets at midnight UTC.")
            q = self.hits[who]
            while q and now - q[0] > 3600:
                q.popleft()
            if len(q) >= self.per_hour:
                wait = int(3600 - (now - q[0])) // 60 + 1
                return (f"You've reached the limit of {self.per_hour} {self.what} an hour. "
                        f"Try again in about {wait} minutes.")
            q.append(now)
            self.day_count += 1
            return None


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


# Locally the limits are high enough never to get in the way.
ask_limiter = Limiter(_int("ASK_PER_HOUR", 20 if PUBLIC else 10_000),
                      _int("ASK_PER_DAY", 400 if PUBLIC else 1_000_000), "new questions")
# Suggesting questions costs a call too, but shouldn't use up a visitor's answers.
suggest_limiter = Limiter(_int("SUGGEST_PER_HOUR", 15 if PUBLIC else 10_000),
                          _int("SUGGEST_PER_DAY", 300 if PUBLIC else 1_000_000), "suggestion requests")
feedback_limiter = Limiter(_int("FEEDBACK_PER_HOUR", 30), _int("FEEDBACK_PER_DAY", 2000),
                           "feedback messages")


# Saved answers are free and unlimited, so records need a cap of their own: past it they are skipped.
question_limiter = Limiter(_int("QUESTIONS_PER_HOUR", 120 if PUBLIC else 10_000),
                           _int("QUESTIONS_PER_DAY", 10_000 if PUBLIC else 1_000_000), "question records")


ANSWER_TIMEOUT_S = max(1, _int("ANSWER_TIMEOUT_S", 30))      # most answers take 3 to 10


class TooSlow(Exception):
    pass


def within(seconds: float, events):
    """Pass on `events` (an iterator), raising TooSlow once `seconds` have gone by in total.

    It runs in its own thread, because a model call that hangs can't be interrupted. That
    thread carries on after TooSlow, so an answer that is merely late can still be saved."""
    import contextvars
    import queue
    q: queue.Queue = queue.Queue()
    end = time.monotonic() + seconds

    def work():
        try:
            for ev in events:
                q.put((ev, None))
            q.put((None, None))
        except BaseException as e:       # noqa: BLE001 - raised again by the reader below
            q.put((None, e))

    threading.Thread(target=contextvars.copy_context().run, args=(work,), daemon=True).start()
    while True:
        try:
            ev, err = q.get(timeout=max(0, end - time.monotonic()))
        except queue.Empty:
            raise TooSlow from None
        if err:
            raise err
        if ev is None:
            return
        yield ev


class AnswerCache:
    """LRU of finished answers keyed by normalized question, scope and lens."""

    def __init__(self, size: int = 300):
        self.size, self.data, self.lock = size, collections.OrderedDict(), threading.Lock()
        self.prepared: dict[str, dict] = {}      # starters.py: reviewed answers, never evicted or replaced

    @staticmethod
    def key(q: str, conference: str | None, lens: str) -> str:
        return f"{' '.join(q.lower().split())}|{conference or ''}|{lens}"

    def get(self, k: str) -> dict | None:
        if k in self.prepared:
            return self.prepared[k]
        with self.lock:
            if k in self.data:
                self.data.move_to_end(k)
                return self.data[k]
        return None

    def put(self, k: str, ev: dict) -> None:
        with self.lock:
            self.data[k] = ev
            self.data.move_to_end(k)
            while len(self.data) > self.size:
                self.data.popitem(last=False)


answer_cache = AnswerCache(_int("ANSWER_CACHE_SIZE", 300))

_fs = None


def _firestore():
    global _fs
    if _fs is None:
        from google.cloud import firestore      # ui extra; only needed when deployed
        _fs = firestore.Client(database=os.environ.get("FIRESTORE_DATABASE", "(default)"))
    return _fs


def save_feedback(rec: dict) -> None:
    rec = {**rec, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
           "revision": os.environ.get("K_REVISION", "local")}
    if os.environ.get("FEEDBACK_STORE", "").lower() == "firestore":
        # the page reuses an id when a comment follows a rating: keep the latest
        _firestore().collection(FEEDBACK_COLLECTION).document(rec["id"]).set(rec)
    else:
        FEEDBACK_FILE.parent.mkdir(parents=True, exist_ok=True)
        with FEEDBACK_FILE.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def question_record(q: str, conference: str | None, lens: str, src: str, ev: dict, from_cache: bool,
                    waited: float) -> dict:
    """What questions.py needs to know about one question and how it was answered."""
    return {"q": q, "conference": conference or None, "lens": lens,
            "src": src if src in QUESTION_SOURCES else "link",
            "outcome": "timeout" if ev.get("slow") else ev.get("type"), "kind": ev.get("kind"), "routed_by": ev.get("routed_by"),
            # topic search found nothing: did the program facts answer it instead?
            "covered": ev.get("covered"), "fallback": bool(ev.get("fallback")),
            "from_cache": from_cache, "latency_s": None if from_cache else round(waited, 2)}     # the whole wait, routing included


def save_question(rec: dict) -> None:
    """Never raises: losing a record must not cost a visitor their answer."""
    try:
        now = dt.datetime.now(dt.timezone.utc)
        rec = {**rec, "at": now.isoformat(timespec="seconds"), "revision": os.environ.get("K_REVISION", "local")}
        if os.environ.get("FEEDBACK_STORE", "").lower() == "firestore":
            _firestore().collection(QUESTIONS_COLLECTION).add(
                {**rec, "expire_at": now + dt.timedelta(days=QUESTION_DAYS)}, timeout=5)
        else:
            QUESTIONS_FILE.parent.mkdir(parents=True, exist_ok=True)
            with QUESTIONS_FILE.open("a") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception as e:           # noqa: BLE001 - the type only: the message could quote the question
        print(f"[questions] not saved ({type(e).__name__})", flush=True)

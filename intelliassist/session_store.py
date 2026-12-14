"""Keeps the indexed documents alive across a browser reload.

A reload gives the browser a brand-new Streamlit session, which would normally lose
the index. After indexing, the index is saved here under a random id that is put in the
page URL (?s=<id>). When the page is reloaded the id is still in the URL, so the index can
be restored without uploading the files again.

Process-wide, in memory only (nothing is written to disk), bounded by size and age.
No Streamlit imports, so it is unit-testable.
"""
import secrets
import threading
import time
from collections import OrderedDict

MAX_ENTRIES = 5
TTL_SECONDS = 3 * 60 * 60

_lock = threading.Lock()
_store: "OrderedDict[str, tuple[float, dict]]" = OrderedDict()


def new_id() -> str:
    return secrets.token_urlsafe(9)


def _purge(now: float) -> None:
    for key in [k for k, (ts, _) in _store.items() if now - ts > TTL_SECONDS]:
        del _store[key]
    while len(_store) > MAX_ENTRIES:
        _store.popitem(last=False)  # drop the oldest


def save(session_id: str, payload: dict) -> None:
    with _lock:
        now = time.time()
        _store[session_id] = (now, payload)
        _store.move_to_end(session_id)
        _purge(now)


def load(session_id: str | None):
    """The saved payload, or None if unknown or expired."""
    if not session_id:
        return None
    with _lock:
        _purge(time.time())
        entry = _store.get(session_id)
        return entry[1] if entry else None


def discard(session_id: str | None) -> None:
    with _lock:
        _store.pop(session_id, None)

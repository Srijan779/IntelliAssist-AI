from intelliassist import session_store


def setup_function(_):
    session_store._store.clear()


def test_save_and_load_roundtrip():
    sid = session_store.new_id()
    session_store.save(sid, {"chunks": ["a"]})
    assert session_store.load(sid) == {"chunks": ["a"]}
    assert session_store.load("unknown") is None and session_store.load(None) is None


def test_discard():
    session_store.save("x", {"a": 1})
    session_store.discard("x")
    assert session_store.load("x") is None


def test_oldest_entries_are_dropped():
    for i in range(session_store.MAX_ENTRIES + 2):
        session_store.save(f"id{i}", {"i": i})
    assert session_store.load("id0") is None
    assert session_store.load(f"id{session_store.MAX_ENTRIES + 1}") == {"i": session_store.MAX_ENTRIES + 1}


def test_expired_entries_are_dropped(monkeypatch):
    session_store.save("old", {"a": 1})
    now = session_store.time.time()
    monkeypatch.setattr(session_store.time, "time", lambda: now + session_store.TTL_SECONDS + 1)
    assert session_store.load("old") is None

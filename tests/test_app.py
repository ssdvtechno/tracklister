import threading
import time

from tracklister import app


def test_several_sets_run_two_at_a_time(monkeypatch):
    api = app.Api.__new__(app.Api)  # skip Spotify auth setup
    api.jobs, api._slots = {}, threading.Semaphore(app.PARALLEL_SETS)
    gate = threading.Event()
    monkeypatch.setattr(api, "_run", lambda job_id, text: gate.wait(5))

    ids = [api.start(f"https://youtu.be/{i}") for i in range(3)]
    time.sleep(0.2)
    try:
        assert sorted(api.poll(i)["phase"] for i in ids) == ["loading", "loading", "queued"]
    finally:
        gate.set()
    time.sleep(0.2)
    assert all(api.poll(i)["phase"] == "loading" for i in ids)  # the queued one got its turn

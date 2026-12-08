from __future__ import annotations

import threading
from collections.abc import Callable

from app.replay.match_replay import MatchReplay


def run_match_replay(match_id: str, events: list[dict], interval_seconds: int = 3, stats_db=None):
    replay = MatchReplay(match_id=match_id, events=events, interval_seconds=interval_seconds, stats_db=stats_db)
    return list(replay.replay())


def start_match_replay(match_id: str, events: list[dict], interval_seconds: int, on_event: Callable, stats_db=None) -> threading.Thread:
    replay = MatchReplay(match_id=match_id, events=events, interval_seconds=interval_seconds, stats_db=stats_db)

    def worker():
        for result in replay.replay():
            on_event(result)

    thread = threading.Thread(target=worker, name=f"match-replay-{match_id}", daemon=True)
    thread.start()
    return thread

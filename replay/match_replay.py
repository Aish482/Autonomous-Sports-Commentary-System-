import time
from typing import Any, Iterator

from app.agents.supervisor import SupervisorAgent
from app.replay.game_state import GameState


class MatchReplay:
    def __init__(self, match_id: str, events: list[dict[str, Any]], interval_seconds: int = 3, stats_db: Any = None):
        self.match_id = match_id
        self.events = events
        self.interval_seconds = interval_seconds
        self.game_state = GameState(match_id)
        self.supervisor = SupervisorAgent()
        self.stats_db = stats_db

    def replay(self) -> Iterator[dict[str, Any]]:
        for event in self.events:
            self.game_state.update_event(event)
            snapshot = self.game_state.snapshot()
            snapshot["bowler"] = event.get("bowler", snapshot.get("bowler"))
            response = self.supervisor.route_event(event, snapshot, self.stats_db)
            yield {
                "event": event,
                "commentary": response["commentary"],
                "game_state": snapshot,
            }
            time.sleep(self.interval_seconds)

from typing import Any


class GameState:
    def __init__(self, match_id: str):
        self.match_id = match_id
        self.score = {"runs": 0, "wickets": 0, "overs": "0.0"}
        self.current_batter = "Player A"
        self.batting_team = "Team A"
        self.bowling_team = "Team B"
        self.status = "not_started"

    def update_event(self, event: dict[str, Any]) -> None:
        runs = int(event.get("runs", 0))
        self.score["runs"] += runs

        if event.get("wicket"):
            self.score["wickets"] += 1

        over = event.get("over", self.score["overs"])
        self.score["overs"] = over
        self.current_batter = event.get("batter", self.current_batter)
        self.status = "live"

    def snapshot(self) -> dict[str, Any]:
        overs = 0.0
        try:
            over_text = str(self.score["overs"])
            over_number, ball_number = over_text.split(".", 1)
            overs = int(over_number) + int(ball_number) / 6
        except (ValueError, IndexError):
            overs = 0.0

        return {
            "match_id": self.match_id,
            "score": self.score,
            "batting_team": self.batting_team,
            "bowling_team": self.bowling_team,
            "current_batter": self.current_batter,
            "bowler": None,
            "run_rate": round(self.score["runs"] / overs, 2) if overs > 0 else 0.0,
            "status": self.status,
        }

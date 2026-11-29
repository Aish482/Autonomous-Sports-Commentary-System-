from typing import Any


def get_live_score(game_state: dict[str, Any]) -> dict[str, Any]:
    return {
        "score": game_state.get("score", {"runs": 0, "wickets": 0, "overs": "0.0"}),
        "batting_team": game_state.get("batting_team"),
        "bowling_team": game_state.get("bowling_team"),
    }


def get_player_stats(db_conn: Any, player_name: str) -> dict[str, Any]:
    return {"player": player_name, "runs": 0, "balls": 0, "strike_rate": 0.0}


def get_match_summary(game_state: dict[str, Any]) -> dict[str, Any]:
    return {
        "match_id": game_state.get("match_id"),
        "status": game_state.get("status"),
        "score": game_state.get("score"),
    }

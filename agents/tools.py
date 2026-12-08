from typing import Any

from sqlalchemy import text


def get_live_score(game_state: dict[str, Any]) -> dict[str, Any]:
    return {
        "score": game_state.get("score", {"runs": 0, "wickets": 0, "overs": "0.0"}),
        "batting_team": game_state.get("batting_team"),
        "bowling_team": game_state.get("bowling_team"),
    }


def get_player_stats(db_conn: Any, player_name: str) -> dict[str, Any]:
    if db_conn is not None:
        row = db_conn.execute(text("""
            SELECT COALESCE(SUM(runs_batter), 0) AS runs,
                   COUNT(*) AS balls
            FROM deliveries
            WHERE batter = :player_name
        """), {"player_name": player_name}).mappings().first()

        if row:
            runs = int(row["runs"])
            balls = int(row["balls"])
            return {
                "player": player_name,
                "runs": runs,
                "balls": balls,
                "strike_rate": round((runs * 100 / balls), 2) if balls else 0.0,
            }

    return {"player": player_name, "runs": 0, "balls": 0, "strike_rate": 0.0}


def get_match_summary(game_state: dict[str, Any]) -> dict[str, Any]:
    return {
        "match_id": game_state.get("match_id"),
        "status": game_state.get("status"),
        "score": game_state.get("score"),
    }


def get_match_deliveries(db_conn: Any, match_id: str) -> list[dict[str, Any]]:
    if db_conn is None:
        return []

    rows = db_conn.execute(text("""
        SELECT inning, over_no, ball_no, batter, bowler,
               runs_batter, runs_extras, total_runs, wicket_kind, player_out
        FROM deliveries
        WHERE match_id = :match_id
        ORDER BY inning, over_no, ball_no
    """), {"match_id": match_id}).mappings()

    events = []
    for row in rows:
        events.append({
            "runs": int(row["total_runs"]),
            "batter": row["batter"],
            "bowler": row["bowler"],
            "over": f"{row['over_no']}.{row['ball_no']}",
            "wicket": bool(row["wicket_kind"]),
            "wicket_reason": row["wicket_kind"] or "",
        })
    return events

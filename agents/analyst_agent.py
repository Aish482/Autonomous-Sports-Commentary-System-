from typing import Any

from app.agents.tools import get_player_stats


def analyze_match_context(event: dict[str, Any], stats_db: Any) -> dict[str, Any]:
    batter = event.get("batter")
    player_stats = get_player_stats(stats_db, batter) if stats_db is not None and batter else None

    runs = int(event.get("runs", 0))
    wickets = bool(event.get("wicket", False))

    if wickets:
        insight = "A wicket has fallen on this delivery; the batting side needs a rebuilding partnership."
    elif runs >= 4:
        insight = "The batter scored a boundary and shifted momentum on this delivery."
    elif runs == 0:
        insight = "The delivery produced no runs and the bowler maintained control."
    else:
        insight = f"The batter added {runs} run{'s' if runs != 1 else ''} to the score."

    return {
        "event": event,
        "player_stats": player_stats,
        "insight": insight,
    }

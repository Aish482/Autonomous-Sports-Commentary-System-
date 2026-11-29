from typing import Any


def analyze_match_context(event: dict[str, Any], stats_db: Any) -> dict[str, Any]:
    return {
        "event": event,
        "current_run_rate": 8.5,
        "required_rate": 10.0,
        "partnership": {"runs": 18, "balls": 11},
        "insight": "The batting side is accelerating, while the bowling side needs a breakthrough.",
    }

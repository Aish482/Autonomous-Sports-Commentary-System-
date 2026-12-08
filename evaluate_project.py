from __future__ import annotations

import sys
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from app.agents.qa_agent import answer_question
from app.agents.commentary_agent import generate_commentary
from app.ml.eval_judge import heuristic_score


GAME_STATE = {
    "match_id": "demo_match_001",
    "score": {"runs": 128, "wickets": 3},
    "overs": "14.2",
    "current_batter": "Virat Kohli",
    "bowler": "Jasprit Bumrah",
    "run_rate": 8.97,
}


def evaluate_qa() -> dict:
    test_file = Path("data/qa_test_set.json")
    tests = json.loads(test_file.read_text(encoding="utf-8"))
    passed = 0

    for test in tests:
        answer = answer_question(test["question"], GAME_STATE, {})
        if test["expected"].lower() in answer.lower():
            passed += 1

    return {"test_count": len(tests), "passed": passed, "accuracy": passed / len(tests)}


def evaluate_commentary() -> dict:
    events = [
        {"runs": 0, "batter": "Virat Kohli", "bowler": "Jasprit Bumrah", "over": "14.2", "wicket": False},
        {"runs": 4, "batter": "Rohit Sharma", "bowler": "Mohammed Siraj", "over": "15.1", "wicket": False},
        {"runs": 6, "batter": "Virat Kohli", "bowler": "Jasprit Bumrah", "over": "15.2", "wicket": False},
        {"runs": 0, "batter": "Rohit Sharma", "bowler": "Jasprit Bumrah", "over": "15.3", "wicket": True, "wicket_reason": "caught"},
    ]

    scores = [heuristic_score(generate_commentary(event), event) for event in events]
    factual = sum(score["factual_accuracy"] for score in scores) / len(scores)
    quality = sum(score["quality"] for score in scores) / len(scores)
    return {"test_count": len(events), "factual_accuracy": factual, "quality": quality}


if __name__ == "__main__":
    print(json.dumps({"qa": evaluate_qa(), "commentary": evaluate_commentary()}, indent=2))

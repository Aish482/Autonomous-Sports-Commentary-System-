from typing import Any

from app.agents.commentary_agent import generate_commentary
from app.agents.analyst_agent import analyze_match_context
from app.agents.qa_agent import answer_question


class SupervisorAgent:
    def __init__(self):
        self.name = "supervisor"

    def route_event(self, event: dict[str, Any], game_state: dict[str, Any], stats_db: Any = None) -> dict[str, Any]:
        commentary = generate_commentary(event)
        analysis = analyze_match_context(event, stats_db)
        return {
            "commentary": commentary,
            "analysis": analysis,
            "game_state": game_state,
        }

    def answer_viewer_question(self, question: str, game_state: dict[str, Any], stats_db: Any = None) -> str:
        analysis = analyze_match_context({"question": question}, stats_db)
        return answer_question(question, game_state, analysis)

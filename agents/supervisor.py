from typing import Any, TypedDict

from app.agents.commentary_agent import generate_commentary
from app.agents.analyst_agent import analyze_match_context
from app.agents.qa_agent import answer_question
from app.ml.mlflow_setup import log_run
from app.ml.eval_judge import heuristic_score, llm_judge_score


class SupervisorState(TypedDict, total=False):
    event: dict[str, Any]
    question: str
    game_state: dict[str, Any]
    stats_db: Any
    analysis: dict[str, Any]
    commentary: str
    answer: str


class SupervisorAgent:
    def __init__(self):
        self.name = "supervisor"

    def _build_graph(self):
        try:
            from langgraph.graph import StateGraph, END

            graph = StateGraph(SupervisorState)

            def analyst(state: SupervisorState):
                return {"analysis": analyze_match_context(state.get("event", {}), state.get("stats_db"))}

            def commentator(state: SupervisorState):
                return {"commentary": generate_commentary(state["event"])}

            def qa(state: SupervisorState):
                context = analyze_match_context({"question": state["question"]}, state.get("stats_db"))
                return {"answer": answer_question(state["question"], state["game_state"], context)}

            def route(state: SupervisorState):
                return "analyst" if "event" in state else "qa"

            graph.add_node("analyst", analyst)
            graph.add_node("commentator", commentator)
            graph.add_node("qa", qa)
            graph.set_conditional_entry_point(route)
            graph.add_edge("analyst", "commentator")
            graph.add_edge("commentator", END)
            graph.add_edge("qa", END)
            return graph.compile()
        except Exception:
            return None

    def route_event(self, event: dict[str, Any], game_state: dict[str, Any], stats_db: Any = None) -> dict[str, Any]:
        graph = self._build_graph()
        if graph:
            result = graph.invoke({"event": event, "game_state": game_state, "stats_db": stats_db})
            commentary = result.get("commentary", generate_commentary(event))
            analysis = result.get("analysis", analyze_match_context(event, stats_db))
        else:
            analysis = analyze_match_context(event, stats_db)
            commentary = generate_commentary(event)

        judge = heuristic_score(commentary, event)
        quality = llm_judge_score(commentary, event)
        log_run(
            params={"agent": "commentary", "runs": event.get("runs", 0), "wicket": event.get("wicket", False), "prompt_version": "v1-grounded"},
            metrics={"commentary_length": len(commentary), "factual_accuracy": judge["factual_accuracy"], "fluency": judge["fluency"], "excitement": judge["excitement"], "quality": quality},
            tags={"match_id": str(game_state.get("match_id", "unknown")), "judge": "heuristic-plus-llm-fallback"},
        )
        return {
            "commentary": commentary,
            "analysis": analysis,
            "game_state": game_state,
        }

    def answer_viewer_question(self, question: str, game_state: dict[str, Any], stats_db: Any = None) -> str:
        graph = self._build_graph()
        if graph:
            result = graph.invoke({"question": question, "game_state": game_state, "stats_db": stats_db})
            answer = result.get("answer", answer_question(question, game_state, {}))
        else:
            answer = answer_question(question, game_state, analyze_match_context({"question": question}, stats_db))

        log_run(
            params={"agent": "qa", "question": question[:250]},
            metrics={"answer_length": len(answer)},
            tags={"match_id": str(game_state.get("match_id", "unknown"))},
        )
        return answer

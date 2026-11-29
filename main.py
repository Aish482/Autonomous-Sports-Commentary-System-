from fastapi import FastAPI
from pydantic import BaseModel

from app.agents.supervisor import SupervisorAgent
from app.monitoring.exporters import metrics_payload, record_commentary_event, record_question

app = FastAPI(title="Autonomous Sports Commentary API")


class MatchEvent(BaseModel):
    runs: int = 0
    batter: str = "Batter"
    bowler: str = "Bowler"
    over: str = "0.0"
    wicket: bool = False
    wicket_reason: str = "caught"


class QARequest(BaseModel):
    question: str
    game_state: dict = {"match_id": "demo_match_001", "score": {"runs": 128, "wickets": 3}, "overs": "14.2", "current_batter": "Virat Kohli", "bowler": "Jasprit Bumrah", "run_rate": 8.97}


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "sports-commentary-api"}


@app.get("/metrics")
def get_metrics():
    return metrics_payload()


@app.post("/api/commentary")
def generate_commentary_api(event: MatchEvent):
    supervisor = SupervisorAgent()
    result = supervisor.route_event(event.model_dump(), {"match_id": "demo_match_001", "score": {"runs": 128, "wickets": 3}, "overs": "14.2", "current_batter": "Virat Kohli", "bowler": "Jasprit Bumrah", "run_rate": 8.97})
    record_commentary_event()
    return {"commentary": result["commentary"], "analysis": result["analysis"]}


@app.post("/api/qa")
def answer_question_api(payload: QARequest):
    supervisor = SupervisorAgent()
    answer = supervisor.answer_viewer_question(payload.question, payload.game_state)
    record_question()
    return {"question": payload.question, "answer": answer}


@app.get("/api/status")
def api_status():
    return {"status": "ready", "agents": ["supervisor", "commentary", "analyst", "qa"], "monitoring": ["prometheus", "mlflow"]}

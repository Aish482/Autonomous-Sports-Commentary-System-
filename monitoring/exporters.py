from prometheus_client import Counter, Histogram, Gauge, generate_latest

commentary_events = Counter("commentary_events_total", "Total commentary events generated")
question_requests = Counter("viewer_questions_total", "Total viewer questions answered")
commentary_latency = Histogram("commentary_generation_seconds", "Time to generate commentary")
tts_latency = Histogram("tts_generation_seconds", "Time to generate spoken answer")
replay_deliveries = Counter("replay_deliveries_total", "Total deliveries replayed")
agent_errors = Counter("agent_errors_total", "Total agent or service errors")
active_matches = Gauge("active_matches", "Number of active replay matches")
cost_per_match = Gauge("cost_per_match_usd", "Estimated infrastructure cost per match replay")
match_uptime = Gauge("system_uptime_ratio", "Estimated system uptime ratio")


def record_commentary_event():
    commentary_events.inc()


def record_question():
    question_requests.inc()


def record_tts_latency(seconds: float):
    tts_latency.observe(seconds)


def record_replay_delivery():
    replay_deliveries.inc()


def record_agent_error():
    agent_errors.inc()


def metrics_payload():
    return generate_latest()

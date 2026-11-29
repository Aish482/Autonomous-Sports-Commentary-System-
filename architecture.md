# System Architecture

## 1. Data ingestion and ETL

- Cricsheet JSON data is downloaded and stored in S3.
- AWS Glue ETL flattens the nested JSON structure into normalized relational tables.
- Data is loaded into Postgres RDS and processed parquet snapshots are written back to S3.

## 2. Replay engine

- A scheduler emits one delivery at a time to simulate a live match.
- The engine updates the in-memory game state.
- Score, overs, player context, and partnerships are synchronized across agents.

## 3. Multi-agent orchestration

- Supervisor routes each ball event to dedicated agents.
- Play-by-play agent narrates the event in an exciting style.
- Analyst agent inspects live stats and partnership trends.
- Q&A agent answers viewer questions in natural language using structured game state.

## 4. Speech pipeline

- Faster-whisper converts spoken viewer questions into text.
- Q&A response text is sent to Kokoro/Indic Parler TTS.
- The audio is streamed back to the frontend.

## 5. Frontend and deployment

- Streamlit provides the live dashboard and chat interface.
- FastAPI exposes APIs for commentary, chat, and health checks.
- Docker Compose manages the service stack.
- Prometheus and Grafana collect runtime telemetry and alerting.

## 6. Monitoring and evaluation

- Model and prompt runs are tracked in MLflow.
- LLM-as-judge evaluates commentary quality.
- Metrics are displayed using Grafana and exported for alerting.

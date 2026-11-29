# Autonomous Sports Commentary System

An end-to-end AI sports commentary platform that replays a cricket match ball-by-ball, generates live spoken commentary from multiple agents, maintains live score and player stats, and allows text/voice Q&A from viewers.

This repository is designed as a full-stack, cloud-ready project aligned with the architecture and technical stack described in the project brief.

## Project Goal

Build a system that:
- ingests ball-by-ball cricket data from Cricsheet
- transforms it into analytics-friendly tables in AWS data services
- replays matches in real time using a game-state engine
- uses a LangGraph multi-agent system for commentary and Q&A
- converts commentary and answers into spoken audio using TTS
- enables text + voice interaction in a Streamlit app
- deploys on AWS EC2 with Docker Compose and monitoring
- logs experiments and evaluations in MLflow

## Architecture Overview

The system follows this layered structure:

1. Data plane
   - S3 raw and processed datasets
   - Glue ETL flattening JSON data
   - PostgreSQL in RDS
   - Lambda / replay scheduler service

2. Core AI stack
   - LangGraph supervisor orchestrating agents
   - Play-by-play commentator agent
   - Analyst agent using SQL tools
   - Q&A agent for viewer questions
   - MLflow evaluation and experiment tracking

3. Audio stack
   - Faster-Whisper for voice-to-text
   - Kokoro / Indic Parler TTS for narration

4. Frontend
   - Streamlit dashboard with match feed, scorecard, audio player, and chat

5. Deployment and monitoring
   - Docker Compose services
   - Prometheus and Grafana
   - EC2 deployment notes

## Repository Structure

```bash
.
├── app/
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── supervisor.py
│   │   ├── commentary_agent.py
│   │   ├── analyst_agent.py
│   │   ├── qa_agent.py
│   │   └── tools.py
│   ├── etl/
│   │   ├── __init__.py
│   │   ├── cricsheet_ingest.py
│   │   ├── glue_job.py
│   │   └── schema.sql
│   ├── replay/
│   │   ├── __init__.py
│   │   ├── match_replay.py
│   │   ├── game_state.py
│   │   └── scheduler.py
│   ├── speech/
│   │   ├── __init__.py
│   │   ├── asr.py
│   │   ├── tts.py
│   │   └── audio_utils.py
│   ├── streamlit_app/
│   │   ├── app.py
│   │   └── config.py
│   ├── monitoring/
│   │   ├── prometheus.yml
│   │   ├── grafana_dashboard.json
│   │   └── exporters.py
│   ├── ml/
│   │   ├── mlflow_setup.py
│   │   ├── eval_judge.py
│   │   └── experiment_tracking.py
│   ├── utils/
│   │   ├── config.py
│   │   ├── logging.py
│   │   └── s3_utils.py
│   └── main.py
├── docs/
│   ├── architecture.md
│   ├── deployment.md
│   ├── final_report_template.md
│   └── aws_setup.md
├── scripts/
│   ├── docker-compose.yml
│   ├── build.sh
│   └── run_ec2.sh
├── .env.example
├── .gitignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── LICENSE
└── README.md
```

## Technology Stack

- LangChain / LangGraph
- Python 3.11+
- PostgreSQL / RDS
- AWS S3, Glue, Lambda, EC2
- Streamlit
- FastAPI
- Open-weight LLMs such as Qwen3
- Faster-Whisper
- Kokoro TTS / Indic Parler-TTS
- MLflow
- Prometheus / Grafana
- Docker / Docker Compose

## Core Features

- Ball-by-ball cricket replay engine
- Real-time game state tracking
- Multi-agent commentary generation
- Analyst queries over structured match stats
- Voice Q&A via speech-to-text and text-to-speech
- Match dashboard with commentary feed and scorecard
- Experiment logging for prompt and model comparison
- Observability and deployment automation

## Setup

### 1. Clone and install

```bash
git clone <repo-url>
cd Autonomous-Sports-Commentary-System
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
# or .venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Environment variables

Copy the sample env file:

```bash
cp .env.example .env
```

Fill in values such as:
- AWS credentials
- RDS connection settings
- LLM model endpoint details
- TTS/ASR service settings
- MLflow tracking URI

### 3. Load sample match data

Use Cricsheet JSON and ingest via the ETL scripts.

### 4. Start the stack

```bash
docker compose up --build
```

## Business Use Cases Covered

- Automated commentary for local leagues and academies
- Regional-language / bilingual match narration
- Interactive viewer stats Q&A
- Accessibility through spoken score narration
- Post-match summaries and highlight recaps

## Evaluation Criteria

This project is designed to measure:
- commentary factual accuracy
- LLM judge quality score
- Q&A answer quality
- end-to-end latency
- ASR accuracy
- system uptime and cost per match

## Optional Stretch Features

- LoRA tuning of a commentary model
- Vision-enabled match footage summarization
- Additional regional-language styles

## License

This project is intended for educational and portfolio use.

## Notes

This is a portfolio-grade architecture starter. The repository includes the core structure, design docs, and implementation skeletons needed to evolve into a deployable system on AWS and EC2.

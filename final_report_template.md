# Final Project Report

## 1. Objective

To build an autonomous sports commentary platform using cricket event data, multi-agent orchestration, speech synthesis, and a live viewer interaction system.

## 2. System components

- Data ingestion and ETL
- Replay engine
- Commentary agents
- Analyst and Q&A agents
- TTS and ASR services
- Streamlit app
- Monitoring and deployment

## 3. Results

- Live ball-by-ball commentary generated from event data
- Q&A support for score and match context
- Speech processing pipeline for voice interaction
- Monitoring and metrics integration

## 4. Evaluation

- Commentary accuracy: target > 95%
- Judge quality score: target > 4/5
- Q&A accuracy: target > 85%
- End-to-end latency: target < 6 seconds

## 5. Cost and operational notes

- Use free-tier and low-cost AWS components where feasible.
- Turn off EC2 instances when not in use.
- Keep secrets in environment variables.

## 6. Limitations and future work

- Real-world production requires robust ETL validation and data quality checks.
- Commentary quality can improve with fine-tuning on real transcripts.
- Regional language TTS and model reliability need domain-specific tuning.

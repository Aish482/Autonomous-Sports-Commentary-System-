# Deployment Guide

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m app.main
```

## Docker Compose

```bash
docker compose up --build
```

## EC2 deployment notes

1. Launch Ubuntu 22.04 EC2.
2. Install Docker and Docker Compose.
3. Clone the repo.
4. Copy the environment file.
5. Run the application stack:

```bash
docker compose up -d
```

6. Expose ports 8000, 8501, 9090, 3000.
7. Configure Security Groups and Nginx reverse proxy if needed.
8. Shut down EC2 when not in active use to reduce cost.

## AWS services

- S3 for raw and processed match data
- Glue for ETL jobs
- RDS PostgreSQL for structured analytics
- Lambda for scheduled triggers or optional event processing
- EC2 for hosting the full Docker stack
- CloudWatch for optional logs and alarms

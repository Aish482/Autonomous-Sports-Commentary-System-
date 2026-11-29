# AWS Setup Notes

## Recommended services

- S3: raw Cricsheet JSON and processed parquet output
- Glue ETL: flatten cricket JSON to normalized tables
- RDS PostgreSQL: analytics tables for matches, deliveries, players, partnerships
- Lambda: optional event scheduling or trigger based workflows
- EC2: run Docker Compose deployment
- SageMaker: optional fine-tuning and model hosting

## Security

- Store credentials in `.env`
- Never commit AWS keys to GitHub
- Use IAM roles where possible
- Restrict network access to required services only

## Cost management

- Prefer free-tier eligible options when possible
- Stop EC2 when not actively demoing
- Only keep required S3 storage and RDS instances running

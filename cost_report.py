import json
import os
from datetime import datetime, timedelta

import boto3


def estimate_cost(hours: float, ec2_hourly_usd: float = 0.0104, ebs_monthly_usd: float = 0.10) -> dict:
    ec2 = hours * ec2_hourly_usd
    storage = ebs_monthly_usd * (hours / (24 * 30))
    total = ec2 + storage
    return {"hours": hours, "ec2_estimate_usd": round(ec2, 4), "storage_estimate_usd": round(storage, 4), "total_estimate_usd": round(total, 4)}


def aws_cost_explorer(days: int = 30):
    if not os.getenv("AWS_ACCESS_KEY_ID"):
        return {"error": "AWS credentials not configured; estimate mode only"}
    ce = boto3.client("ce", region_name=os.getenv("AWS_REGION", "us-east-1"))
    end = datetime.utcnow().date()
    start = end - timedelta(days=days)
    response = ce.get_cost_and_usage(TimePeriod={"Start": start.isoformat(), "End": end.isoformat()}, Granularity="MONTHLY", Metrics=["UnblendedCost"])
    return response


if __name__ == "__main__":
    print(json.dumps({"estimate": estimate_cost(float(os.getenv("DEMO_RUNTIME_HOURS", "1"))), "aws": aws_cost_explorer()}, indent=2))

import json
from app.replay.scheduler import run_match_replay


def lambda_handler(event, context):
    match_id = event.get("match_id", "lambda_match")
    deliveries = event.get("deliveries", [])
    interval = int(event.get("interval_seconds", 3))
    results = run_match_replay(match_id, deliveries, interval)
    return {
        "statusCode": 200,
        "body": json.dumps({"match_id": match_id, "commentary_count": len(results)})
    }

import json


def lambda_handler(event, context):
    deliveries = event.get("deliveries", [])
    match_id = event.get("match_id", "lambda_match")
    interval = int(event.get("interval_seconds", 3))

    score = 0
    wickets = 0
    replay = []

    for index, delivery in enumerate(deliveries, start=1):
        runs = int(delivery.get("runs", 0))
        score += runs
        if delivery.get("wicket"):
            wickets += 1
        replay.append({"ball": index, "runs": runs, "score": score, "wickets": wickets})

    return {
        "statusCode": 200,
        "body": json.dumps({
            "match_id": match_id,
            "interval_seconds": interval,
            "delivery_count": len(deliveries),
            "final_score": {"runs": score, "wickets": wickets},
            "replay": replay,
        })
    }

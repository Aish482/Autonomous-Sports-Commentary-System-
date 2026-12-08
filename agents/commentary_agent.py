import json
import os
import random
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv(override=True)


def _call_llm_commentary(event: dict[str, Any], style: str = "exciting") -> str | None:
    """Call an OpenAI-compatible endpoint; Ollama works when no API key is set."""
    base_url = os.getenv("LLM_BASE_URL")
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "llama3.1:latest")

    if not base_url:
        return None

    try:
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": f"You are a cricket commentator with a {style} style. Write one vivid, factual sentence grounded in the ball-by-ball event."},
                {"role": "user", "content": json.dumps(event)},
            ],
            "temperature": 0.7,
            "max_tokens": 150,
        }
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        response = requests.post(f"{base_url.rstrip('/')}/chat/completions", json=payload, headers=headers, timeout=20)
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return None


def generate_commentary(event: dict[str, Any], style: str = "exciting") -> str:
    llm_text = _call_llm_commentary(event, style)
    if llm_text:
        return llm_text

    runs = event.get("runs", 0)
    batter = event.get("batter", "Batter")
    bowler = event.get("bowler", "Bowler")
    over = event.get("over", "0.0")
    wicket = event.get("wicket", False)

    if wicket:
        reason = event.get("wicket_reason", "caught")
        return f"WICKET! {batter} is out! {reason.upper()}! {bowler} gets the breakthrough! A crucial moment in over {over}!"

    if runs == 0:
        return random.choice([
            f"{batter} pushes it back to the bowler, {bowler} keeps it tight in over {over}.",
            f"A dot ball! {bowler} bowls a tight line and length. {batter} chooses to leave it.",
            f"Excellent bowling from {bowler}! {batter} cannot find a gap.",
        ])

    if runs == 1:
        return random.choice([
            f"{batter} nudges a quick single, and the fielding side is under pressure in over {over}.",
            f"A soft touch for a single from {batter}. {bowler} adjusts his line for the next ball.",
            f"Quick feet from {batter}! A single brings up the partnership.",
        ])

    if runs == 4:
        return random.choice([
            f"{batter} creams it through the covers for four! A brilliant boundary in over {over}!",
            f"FOUR! {batter} times it perfectly! The ball races to the boundary as {bowler} watches in frustration.",
            f"A clean drive from {batter}! Four runs! The crowd goes wild!",
        ])

    if runs == 6:
        return random.choice([
            f"{batter} launches that into the stands! SIX runs! And the crowd erupts in over {over}!",
            f"MAXIMUM! {batter} sends {bowler}'s delivery way beyond the boundary ropes!",
            f"Over the roof! {batter} has absolutely clobbered that for six!",
        ])

    return random.choice([
        f"{batter} gets {runs} runs from that delivery, keeping the scoreboard moving in over {over}.",
        f"A good shot from {batter}! {runs} runs added to the total.",
        f"{batter} finds the gap and scampers for {runs} runs!",
    ])

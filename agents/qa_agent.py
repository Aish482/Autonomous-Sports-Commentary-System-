import json
import os
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv(override=True)


def _call_llm_answer(question: str, game_state: dict[str, Any], context: dict[str, Any]) -> str | None:
    base_url = os.getenv("LLM_BASE_URL")
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "llama3.1:latest")

    if not base_url:
        return None

    try:
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a cricket match Q&A assistant. Answer only using the provided match context and avoid hallucinations."},
                {"role": "user", "content": json.dumps({"question": question, "game_state": game_state, "context": context})},
            ],
            "temperature": 0.2,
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


def answer_question(question: str, game_state: dict[str, Any], context: dict[str, Any]) -> str:
    llm_answer = _call_llm_answer(question, game_state, context)
    if llm_answer:
        return llm_answer

    q = question.lower()

    # Score-related questions
    if "score" in q or "runs" in q:
        score = game_state.get('score', {'runs': 0, 'wickets': 0})
        return f"The current score is {score['runs']}/{score['wickets']}."
    
    # Bowler-related questions
    if "bowler" in q:
        bowler = game_state.get('bowler', 'the bowler')
        if "who" in q:
            return f"The bowler currently bowling is {bowler}."
        return f"{bowler} is bowling this over."
    
    # Batter/Striker-related questions
    if ("batter" in q or "batting" in q or "striker" in q) and "who" in q:
        batter = game_state.get('current_batter', 'the striker')
        return f"The batter at the crease is {batter}."
    
    # Partnership questions
    if "partnership" in q:
        return "The current partnership is building steadily and is putting pressure back on the bowlers."
    
    # Over information
    if "over" in q:
        overs = game_state.get('overs', '0.0')
        return f"The current over is {overs}."
    
    # Run rate
    if "run rate" in q or "rate" in q:
        return f"The run rate is currently {game_state.get('run_rate', 8.97)} runs per over."
    
    # Fallback
    return f"Based on the current match state: Score is {game_state.get('score', {'runs': 0, 'wickets': 0})['runs']}/{game_state.get('score', {'runs': 0, 'wickets': 0})['wickets']}, {game_state.get('current_batter', 'Batter')} is batting, and {game_state.get('bowler', 'Bowler')} is bowling."

import json
from openai import OpenAI
from .config import settings

def ask_ai(instructions: str, payload: dict) -> dict | None:
    if not settings.openai_api_key:
        return None
    client = OpenAI(api_key=settings.openai_api_key)
    response = client.responses.create(
        model=settings.openai_model,
        instructions=instructions + "\nReturn only a valid JSON object. Do not invent product facts, prices, integrations, or verified root causes.",
        input=json.dumps(payload, ensure_ascii=False),
    )
    raw = response.output_text
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError):
        return {"ai_note": "The model response could not be parsed as JSON.", "raw_summary": str(raw)[:3000]}

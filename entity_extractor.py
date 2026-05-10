# Phase 6 Advanced: LLM-based Entity Extraction

from llm_client import get_llm_response
import json


def extract_entities(user_input):
    prompt = f"""
Extract structured information from the message below.

Return ONLY valid JSON with keys:
- cake
- size
- location
- intent

Rules:
- If not present, return null
- Do NOT add extra text

Message:
{user_input}
"""

    response = get_llm_response(prompt)

    try:
        data = json.loads(response)
    except:
        data = {
            "cake": None,
            "size": None,
            "location": None,
            "intent": None
        }

    return data
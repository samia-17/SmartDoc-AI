import json
import traceback

from google import genai

from settings import GEMINI_API_KEY, GEMINI_MODEL


def analyze_document(content: str) -> dict:
    if not GEMINI_API_KEY:
        raise RuntimeError("Gemini API key is not configured")

    client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = f"""
Role:
You are a careful document analyst.

Task:
Summarize and classify the supplied document.

Context:
Use only the provided document content.
Do not invent missing facts.

Format:
Return valid JSON with exactly these fields:
{{
  "summary": "short summary",
  "key_points": ["point 1", "point 2"],
  "category": "technical | business | general",
  "suggested_priority": 1
}}

Document content:
{content}
"""

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config={
                "response_mime_type": "application/json",
            },
        )

        result = json.loads(response.text)

        if result.get("category") not in {"technical", "business", "general"}:
            raise ValueError("Invalid category returned by Gemini")

        if not isinstance(result.get("key_points"), list):
            raise ValueError("Invalid key_points returned by Gemini")

        if not isinstance(result.get("suggested_priority"), int):
            raise ValueError("Invalid suggested_priority returned by Gemini")

        return result

    except Exception as error:
        print("GEMINI ERROR:")
        print(repr(error))
        traceback.print_exc()
        raise
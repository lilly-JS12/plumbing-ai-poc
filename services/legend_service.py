import base64
import json
import re
import google.generativeai as genai
from config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)


def _safe_json_extract(text: str):
    """
    Extract the first valid JSON object from a string safely.
    """
    text = text.replace("```json", "").replace("```", "").strip()

    # Find first { ... } block
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in Gemini response")

    json_text = match.group(0)

    return json.loads(json_text)


def extract_legend_dynamic(legend_bytes: bytes):

    prompt = """
You are a CAD/MEP documentation expert.

Extract ALL information from the PLUMBING LEGEND image.

Rules:
- Detect sections dynamically
- Preserve grouping
- Output JSON ONLY
- No explanations

JSON FORMAT:
{
  "header": {},
  "abbreviations": {},
  "plumbing_system_symbols": {},
  "piping_fittings": [],
  "miscellaneous_notes": [],
  "plumbing_codes": []
}
"""

    image_part = {
        "mime_type": "image/jpeg",
        "data": base64.b64encode(legend_bytes).decode()
    }

    model = genai.GenerativeModel(settings.GEMINI_MODEL)

    response = model.generate_content(
        [image_part, {"text": prompt}],
        generation_config={
            "temperature": 0.0,
            "max_output_tokens": 8192   # IMPORTANT
        }
    )

    raw_text = response.text

    # 🔐 SAFE PARSING
    try:
        return _safe_json_extract(raw_text)
    except Exception as e:
        return {
            "error": "Legend extraction failed",
            "reason": str(e),
            "raw_response_preview": raw_text[:1000]
        }

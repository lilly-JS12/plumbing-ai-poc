import base64
import google.generativeai as genai
from config import settings

genai.configure(api_key=settings.GEMINI_API_KEY)

def analyze_with_gemini(image_bytes, prompt):

    # Normalize to list of images
    if not isinstance(image_bytes, list):
        image_bytes = [image_bytes]

    img_parts = []
    for img in image_bytes:
        img_parts.append({
            "mime_type": "image/jpeg",
            "data": base64.b64encode(img).decode()
        })

    parts = img_parts + [{"text": prompt}]

    # FIXED MODEL NAME
    model = genai.GenerativeModel("gemini-2.0-flash")

    response = model.generate_content(
        parts,
        generation_config={
            "temperature": 0.1,
            "max_output_tokens": 4096
        }
    )

    return response.to_dict()
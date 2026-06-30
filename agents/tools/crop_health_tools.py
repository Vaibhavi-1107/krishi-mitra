"""
crop_health_tools.py
Gemini Vision based cotton disease/health analysis tool.

This intentionally does NOT train a custom model. Instead it uses
Gemini's multimodal vision capability, grounded with reference
context derived from the public Kaggle "cotton leaf disease dataset"
(bacterial_blight, curl_virus, fusarium_wilt, healthy classes) so
the model's output stays within a known, validated label space
rather than hallucinating arbitrary disease names.
"""

import os
import google.generativeai as genai
from PIL import Image

# Reference label space, derived from the verified Kaggle cotton
# leaf disease dataset (seroshkarim/cotton-leaf-disease-dataset):
# bacterial_blight (448 imgs), curl_virus (418 imgs),
# fusarium_wilt (419 imgs), healthy (remainder).
KNOWN_COTTON_CONDITIONS = [
    "bacterial_blight",
    "curl_virus",
    "fusarium_wilt",
    "healthy",
    "uncertain",  # honest fallback when the model isn't confident
]

ANALYSIS_PROMPT = f"""You are an agricultural assistant helping a cotton farmer
in Gujarat, India identify possible leaf disease from a photo.

You must classify the image into EXACTLY ONE of these categories:
{', '.join(KNOWN_COTTON_CONDITIONS)}

Guidance for each category:
- bacterial_blight: angular, water-soaked lesions on leaves, often with yellow halo
- curl_virus: leaves curling upward/downward, crinkled texture, stunted growth
- fusarium_wilt: yellowing and wilting of leaves, often starting from lower leaves, vascular browning
- healthy: green, flat leaves with no visible lesions, curling, or wilting
- uncertain: use this if the image is unclear, not a cotton leaf, or doesn't clearly match the above

Respond in this exact format:
CONDITION: <one of the categories above>
CONFIDENCE: <low/medium/high>
EXPLANATION: <1-2 sentences explaining what you observed>
RECOMMENDATION: <1-2 sentences of practical, safe advice for the farmer>

Keep the recommendation general and safe (e.g. "consult your local Krishi Vigyan
Kendra / agricultural extension officer for pesticide-specific guidance") -
do NOT recommend specific pesticide brand names or dosages.
"""


def analyze_cotton_leaf_image(image_path: str) -> dict:
    """
    Analyzes a cotton leaf photo using Gemini Vision and classifies
    it into a known disease category, with a confidence level and
    safe, general recommendation.

    Args:
        image_path: Local file path to the leaf image (jpg/png).

    Returns:
        dict with condition, confidence, explanation, recommendation.
    """
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        return {"error": "GOOGLE_API_KEY not configured in environment."}

    genai.configure(api_key=api_key)

    try:
        image = Image.open(image_path)
    except Exception as e:
        return {"error": f"Could not open image: {e}"}

    model = genai.GenerativeModel("gemini-2.5-flash-lite")

    try:
        response = model.generate_content([ANALYSIS_PROMPT, image])
        text = response.text.strip()
    except Exception as e:
        return {"error": f"Gemini Vision request failed: {e}"}

    return _parse_response(text)


def _parse_response(text: str) -> dict:
    """Parses the structured text response into a dict. Falls back
    gracefully if the model doesn't follow the format exactly."""
    result = {
        "condition": "uncertain",
        "confidence": "low",
        "explanation": "",
        "recommendation": "",
        "raw_response": text,
    }
    for line in text.splitlines():
        line = line.strip()
        if line.upper().startswith("CONDITION:"):
            val = line.split(":", 1)[1].strip().lower()
            if val in KNOWN_COTTON_CONDITIONS:
                result["condition"] = val
        elif line.upper().startswith("CONFIDENCE:"):
            result["confidence"] = line.split(":", 1)[1].strip().lower()
        elif line.upper().startswith("EXPLANATION:"):
            result["explanation"] = line.split(":", 1)[1].strip()
        elif line.upper().startswith("RECOMMENDATION:"):
            result["recommendation"] = line.split(":", 1)[1].strip()

    return result

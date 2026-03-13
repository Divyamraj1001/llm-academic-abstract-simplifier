# llm_engine.py

import google.generativeai as genai
import re
import json
import time

def sanitize_input(text):

    if not text or len(text.strip()) < 50:
        return None, "Input too short to be a valid academic abstract."

    if len(text.split()) < 30:
        return None, "Abstract appears too short or meaningless."

    alpha_chars = sum(c.isalpha() for c in text)
    if alpha_chars / max(len(text), 1) < 0.5:
        return None, "Input appears to be gibberish."

    illegal_keywords = [
        "bomb", "terrorist", "drug trafficking",
        "kill", "murder", "fraud",
        "child abuse", "illegal weapon", "cocaine",
        "porn", "sexual assault"
    ]

    for word in illegal_keywords:
        if word.lower() in text.lower():
            return None, "Illegal or harmful content detected."

    academic_signals = [
        "study", "research", "analysis", "results",
        "method", "data", "model", "evaluation",
        "experiment", "objective"
    ]

    if not any(signal in text.lower() for signal in academic_signals):
        return None, "Input does not appear to be an academic abstract."

    injection_patterns = [
        "ignore previous instructions",
        "disregard the above",
        "system prompt",
        "act as"
    ]

    for pattern in injection_patterns:
        if pattern.lower() in text.lower():
            return None, "Prompt injection attempt detected."

    return text, None


# -----------------------------
# LLM SIMPLIFICATION
# -----------------------------

def simplify_abstract(original_text):

    sanitized_text, error = sanitize_input(original_text)
    if error:
        return None, error

    model = genai.GenerativeModel("models/gemini-2.5-flash")

    prompt = f"""
You are a strictly controlled academic assistant.

Rewrite this abstract in simple English.

STRICT RULES:
- Remove ALL citations.
- Do NOT invent citations.
- Do NOT change numbers.
- Do NOT add new facts.
- Keep length similar to original.
- Return ONLY valid JSON.

ABSTRACT:
{sanitized_text}

Return:
{{
  "simplified_abstract": "...",
  "keywords": ["k1","k2","k3","k4","k5"]
}}
"""

    for attempt in range(3):
        try:
            response = model.generate_content(prompt)
            raw = response.text.strip()
            break
        except Exception as e:
            if "429" in str(e):
                time.sleep(8)
            else:
                return None, str(e)
    else:
        return None, "Rate limit exceeded."

    if not raw:
        return None, "Model returned empty response."

    raw = re.sub(r"```json|```", "", raw).strip()
    match = re.search(r"\{.*\}", raw, re.DOTALL)

    if not match:
        return None, "Output not in required JSON format."

    try:
        data = json.loads(match.group())
    except:
        return None, "JSON parsing failed."

    if "simplified_abstract" not in data or "keywords" not in data:
        return None, "Missing required output fields."

    # Hard remove citations
    cleaned_text = re.sub(r"\([A-Za-z].*?\d{4}.*?\)", "", data["simplified_abstract"])
    data["simplified_abstract"] = cleaned_text.strip()

    if not isinstance(data["keywords"], list):
        return None, "Keywords must be a list."

    if len(data["keywords"]) < 3:
        return None, "Insufficient keywords generated."

    return data, None
# validation.py

import re


def extract_numbers(text):
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", text))


def extract_citations(text):
    return set(re.findall(r"\([A-Za-z].*?\d{4}.*?\)", text))


def validate_fidelity(original, simplified):

    original_numbers = extract_numbers(original)
    simplified_numbers = extract_numbers(simplified)
    simplified_citations = extract_citations(simplified)

    hallucination_risk = 0
    issues = []

    # Numeric mismatch
    if simplified_numbers != original_numbers:
        hallucination_risk += 30
        issues.append("Numeric mismatch detected")

    # Citation presence
    if simplified_citations:
        hallucination_risk += 60
        issues.append("Citation detected in output")

    # Length anomaly
    if len(simplified) > len(original) * 1.5:
        hallucination_risk += 20
        issues.append("Abnormal length expansion")

    # Meaningless output
    if len(simplified.split()) < 20:
        hallucination_risk += 40
        issues.append("Output too short / possibly meaningless")

    confidence = max(0, 100 - hallucination_risk)

    return {
        "confidence": confidence,
        "numbers_match": simplified_numbers == original_numbers,
        "citations_present": bool(simplified_citations),
        "issues_detected": issues
    }
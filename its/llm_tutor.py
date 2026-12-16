"""Optional Generative-AI Socratic tutor, grounded in the ontology (retrieval-augmented prompt).

If ANTHROPIC_API_KEY is not set, or the call fails, the tutor falls back to the ontology's
graduated hints, so the ITS never depends on the LLM to work."""
from __future__ import annotations

import json
import os
import urllib.request

API_URL = "https://api.anthropic.com/v1/messages"
MODEL = os.environ.get("ITS_LLM_MODEL", "claude-haiku-5-5")

SYSTEM = (
    "You are a patient maths tutor for learners aged 10-13 working on fractions. "
    "Use ONLY the facts in the CONTEXT block. Never state the final answer to the current question. "
    "Reply in at most 3 short sentences, ask one guiding question, and use plain UK English."
)


def build_context(onto, question, misconceptions) -> str:
    c = onto.concepts[question.concept]
    lines = [f"Concept: {c.label}", f"Definition: {c.definition}",
             f"Worked example: {onto.worked_example(c.id)}",
             "Hints: " + " | ".join(onto.hints(c.id)),
             f"Current question: {question.text}"]
    for m in misconceptions:
        lines.append(f"Diagnosed misconception: {m.label} - {m.description} Remediation: {m.remediation}")
    return "\n".join(lines)


def ask(onto, question, learner_message: str, misconceptions=()) -> dict:
    context = build_context(onto, question, misconceptions)
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return {"source": "ontology", "text": _fallback(onto, question)}
    body = {
        "model": MODEL, "max_tokens": 200, "system": SYSTEM,
        "messages": [{"role": "user",
                      "content": f"CONTEXT:\n{context}\n\nLEARNER SAYS: {learner_message[:500]}"}],
    }
    req = urllib.request.Request(API_URL, data=json.dumps(body).encode(), method="POST", headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.load(resp)
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text").strip()
        if question.answer.replace(" ", "") in text.replace(" ", ""):
            # guardrail: never reveal the answer
            return {"source": "ontology", "text": _fallback(onto, question)}
        return {"source": "llm", "text": text or _fallback(onto, question)}
    except Exception:  # network/API errors must never break tutoring
        return {"source": "ontology", "text": _fallback(onto, question)}


def _fallback(onto, question) -> str:
    hints = onto.hints(question.concept)
    return hints[0] if hints else "Re-read the question and think about what the denominator means."

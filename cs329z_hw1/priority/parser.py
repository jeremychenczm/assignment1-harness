import json
import re


_VALID_CATEGORIES = {"urgent", "normal", "ignore"}
_LABEL_PATTERN = re.compile(
    r"\b(urgent|normal|ignore)\b",
    re.IGNORECASE,
)
_NO_REASON = "The model reply gave no reason."
_UNKNOWN_REASON = "Unable to determine a unique category."


def _json_candidates(text: str):
    """The whole reply, then the span from the first '{' to the last '}'."""
    yield text
    start, end = text.find("{"), text.rfind("}")
    if 0 <= start < end:
        yield text[start:end + 1]

def _parse_json(text: str):
    for candidate in _json_candidates(text):
        try:
            data = json.loads(candidate)
        except json.JSONDecodeError:
            continue

        if not isinstance(data, dict):
            continue

        category = data.get("category")
        if not isinstance(category, str):
            continue

        category = category.strip().lower()
        if category not in _VALID_CATEGORIES:
            continue

        reason = data.get("reason")
        if isinstance(reason, str) and reason.strip():
            reason = reason.strip()
        else:
            reason = _NO_REASON

        return {"category": category, "reason": reason}

    return None


def parse_reply(reply) -> dict:
    text = (reply or "").strip()

    # 1. JSON: the whole reply, or an object inside it (code fence, preamble)
    parsed = _parse_json(text)
    if parsed is not None:
        return parsed

    # 2. Regex fallback: exactly one distinct label word in the reply
    candidates = {label.lower() for label in _LABEL_PATTERN.findall(text)}
    if len(candidates) == 1:
        return {"category": candidates.pop(), "reason": text}

    # 3. Missing or ambiguous category
    return {"category": "unknown", "reason": _UNKNOWN_REASON}
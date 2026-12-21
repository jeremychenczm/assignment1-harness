"""Parse and validate model responses for email QA."""

import json

from cs329z_hw1.types import Email

from .types import Decision, QAResult


def _parse_json_object(reply: str) -> dict[str, object] | None:
    """Accept one JSON object as the entire response."""
    try:
        data = json.loads(reply)
    except (ValueError, RecursionError):
        return None

    if not isinstance(data, dict):
        return None

    return data


def parse_decision(
    reply: str,
    by_id: dict[str, Email],
) -> Decision | None:
    """Return a search or answer decision, or None for an invalid reply."""
    data = _parse_json_object(reply)
    if data is None:
        return None

    # Prompt V1 expresses abstention as a single-field object.
    if data == {"action": "unknown"}:
        return {"action": "answer", "answer": None, "support": []}

    action = data.get("action")

    if action == "search":
        if set(data) != {"action", "query"}:
            return None

        query = data["query"]
        if not isinstance(query, str) or not query.strip():
            return None

        return {"action": "search", "query": query.strip()}

    if action != "answer":
        return None

    if set(data) != {"action", "answer", "support"}:
        return None

    answer = data["answer"]
    support = data["support"]

    # Keep accepting the original explicit abstention format.
    if answer is None and support == []:
        return {"action": "answer", "answer": None, "support": []}

    if not isinstance(answer, str) or not answer.strip():
        return None

    if not isinstance(support, list):
        return None

    valid_ids = [
        eid
        for eid in support
        if isinstance(eid, str) and eid in by_id
    ]
    if not valid_ids:
        return None

    return {
        "action": "answer",
        "answer": answer.strip(),
        "support": list(dict.fromkeys(valid_ids)),
    }


def parse_single_hop_answer(
    reply: str,
    by_id: dict[str, Email],
) -> QAResult:
    """Parse the separate single-hop baseline format with one email_id."""
    fallback: QAResult = {"answer": None, "support": []}

    data = _parse_json_object(reply)
    if data is None:
        return fallback

    answer = data.get("answer")
    email_id = data.get("email_id")

    if not isinstance(answer, str) or not answer.strip():
        return fallback

    if not isinstance(email_id, str) or email_id not in by_id:
        return fallback

    return {"answer": answer.strip(), "support": [email_id]}

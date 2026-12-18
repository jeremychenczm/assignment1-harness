from cs329z_hw1.types import Email, LMCallable
from cs329z_hw1.llm import OutputTruncated
from cs329z_hw1.priority.types import PriorityResult

from .prompt import build_messages
from .parser import parse_reply


def classify_email_priority(
        email: Email,
        lm: LMCallable,
) -> PriorityResult:
    messages = build_messages(email)

    try:
        reply = lm(messages)
    except OutputTruncated as exc:
        reply = exc.text

    return parse_reply(reply)

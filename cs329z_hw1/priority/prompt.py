from cs329z_hw1.types import Email, Message
from datetime import datetime
from cs329z_hw1.data import REPO_ROOT
from cs329z_hw1.email_utils import format_email



TASK_DEFINITION = (
    "Classify the email for its recipient as urgent, normal, or ignore."
)

OUTPUT_PROTOCOL = (
    "Return only a JSON object with two keys: "
    "category and reason. "
    "The category must be exactly one of urgent, normal, or ignore. "
    "The reason must be a brief, non-empty explanation."
)

BUSINESS_SPEC = (
    REPO_ROOT / "data" / "priority_rubric.md"
).read_text(encoding="utf-8")

RUBRIC_CLARIFICATIONS = """
Clarifications of the rubric:
- Time pressure can be implied without a clock time. When a person asks this recipient to do something "ASAP", "immediately", "right away", or with an emphatic plea because they are blocked waiting on it, the action is needed the same day: that is urgent. (A mass mailing or advertisement that says "act now" is still ignore: nothing is asked of this recipient in particular.)
- A date or day named in the email is a deadline only if it is when the recipient's own action is due. The date of a meeting, an event, or something another person will deliver is not a deadline for the recipient. A request with no due date of its own is normal.
"""

def build_system_prompt():
    return " ".join([
        TASK_DEFINITION,
        BUSINESS_SPEC, 
        RUBRIC_CLARIFICATIONS,
        OUTPUT_PROTOCOL,   
    ])


def build_user_prompt(email: Email):
    return format_email(email)

def build_messages(email: Email) -> list[Message]:
    return [
        {
            "role": "system",
            "content": build_system_prompt(),
        },
        {
            "role": "user",
            "content": build_user_prompt(email),
        },
    ]
from cs329z_hw1.types import Email, LMCallable
from cs329z_hw1.priority.pipeline import (
    classify_email_priority,
)
from .aggregation import ClassifiedEmail, aggregate
from concurrent.futures import ThreadPoolExecutor
from itertools import repeat

from .aggregation import aggregate
from .prompt import build_messages


_MAX_WORKERS = 8

def _classify_one(email: Email, lm: LMCallable,) -> ClassifiedEmail:
    result = classify_email_priority(email, lm)
    return {"email": email, **result,}

def classify_emails(emails: list[Email], lm: LMCallable,) -> list[ClassifiedEmail]:
    with ThreadPoolExecutor(max_workers=_MAX_WORKERS) as executor:
        return list(executor.map(_classify_one, emails, repeat(lm)))
    
def generate_daily_digest(emails, lm: LMCallable,) -> str:
    if not emails:
        return "No emails to summarize."
    classified = classify_emails(emails, lm)

    urgent_threads, normal_threads = aggregate(classified)
    if not urgent_threads and not normal_threads:
        return "No relevant emails to summarize."
    
    messages = build_messages(urgent_threads,normal_threads,)
    digest = lm(messages)
    return digest
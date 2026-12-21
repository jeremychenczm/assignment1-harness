"""Manage retrieved email evidence for multi-hop QA."""

from cs329z_hw1.types import Email


def add_emails(
    by_id: dict[str, Email],
    emails: list[Email],
) -> None:
    """Deduplicate emails by ID while preserving first-seen order."""

    for email in emails:
        by_id[email["id"]] = email


def build_evidence(
    by_id: dict[str, Email],
) -> list[Email]:
    """Return complete emails for the language model."""

    return list(by_id.values())
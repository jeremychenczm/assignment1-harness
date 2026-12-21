"""Shared input, decision, and result types for email QA."""

from collections.abc import Callable
from typing import Literal, TypedDict

from cs329z_hw1.types import Email


SearchFn = Callable[[str, int], list[Email]]


class SearchDecision(TypedDict):
    action: Literal["search"]
    query: str


class AnswerDecision(TypedDict):
    action: Literal["answer"]
    answer: str | None
    support: list[str]


Decision = SearchDecision | AnswerDecision


class QAResult(TypedDict):
    answer: str | None
    support: list[str]
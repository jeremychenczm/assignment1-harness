from typing import Literal, TypedDict

PriorityCategory = Literal[
    "urgent",
    "normal",
    "ignore",
    "unknown",
]

class PriorityResult(TypedDict):
    category: PriorityCategory
    reason: str
from dataclasses import dataclass, field

from cs329z_hw1.tokenizer import tokenize
from cs329z_hw1.types import Email


def normalize_query(query: str) -> frozenset[str]:
    """Represent a BM25 query by its distinct terms."""
    return frozenset(tokenize(query))


@dataclass
class QAState:
    """Create one instance per question and reuse it across retrieval rounds."""

    question: str
    query_history: list[str] = field(default_factory=list)
    evidence: dict[str, Email] = field(default_factory=dict)

    def has_searched(self, query: str) -> bool:
        """Check for a previous BM25 query with the same set of terms."""
        key = normalize_query(query)
        return any(
            normalize_query(previous) == key
            for previous in self.query_history
        )

    def record_search(self, query: str, emails: list[Email]) -> None:
        """Call once after a search returns, including when it returns no emails."""
        self.query_history.append(query)
        for email in emails:
            self.evidence[email["id"]] = email
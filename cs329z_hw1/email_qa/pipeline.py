"""Run bounded multi-hop retrieval for one email question at a time."""

from cs329z_hw1.types import LMCallable

from .config import QAConfig
from .parser import parse_decision
from .prompt import build_messages
from .state import QAState
from .types import QAResult, SearchFn


class EmailQAPipeline:

    def __init__(
        self,
        search: SearchFn,
        lm: LMCallable,
        config: QAConfig | None = None,
    ) -> None:
        self.search = search
        self.lm = lm
        self.config = config if config is not None else QAConfig()

    def run(self, question: str) -> QAResult:
        state = QAState(question=question)
        query = question

        while len(state.query_history) < self.config.max_hops:

            if state.has_searched(query):
                break

            emails = self.search(query, self.config.k)
            state.record_search(query, emails)

            messages = build_messages(
                state,
                remaining_searches=(
                    self.config.max_hops - len(state.query_history)
                ),
            )

            reply = self.lm(messages)

            decision = parse_decision(reply, state.evidence)

            if decision is None:
                break

            if decision["action"] == "answer":
                return {
                    "answer": decision["answer"],
                    "support": decision["support"],
                }

            query = decision["query"]

        return {"answer": None, "support": []}
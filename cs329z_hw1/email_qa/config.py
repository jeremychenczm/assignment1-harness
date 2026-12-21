from dataclasses import dataclass

MAX_SEARCH_CALLS = 3


@dataclass(frozen=True)
class QAConfig:

    k: int = 5
    max_hops: int = MAX_SEARCH_CALLS

    def __post_init__(self) -> None:

        if type(self.k) is not int or type(self.max_hops) is not int:
            raise TypeError("k and max_hops must be integers")

        if self.k < 1:
            raise ValueError("k must be positive")

        if not 1 <= self.max_hops <= MAX_SEARCH_CALLS:
            raise ValueError(
                f"max_hops must be between 1 and {MAX_SEARCH_CALLS}"
            )
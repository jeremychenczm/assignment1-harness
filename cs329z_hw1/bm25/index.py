"""Dynamic BM25 index with dictionary-encoded forward lists."""

from array import array
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field

from cs329z_hw1.tokenizer import tokenize


def _count_terms(tokens) -> dict[str, int]:
    tf = defaultdict(int)
    for token in tokens:
        tf[token] += 1
    return tf


@dataclass
class BM25Index:
    postings: dict[str, dict[int, int]]    # inverted index {token: {doc_id: freq}}
    doc_terms: dict[int, array]            # forward index {doc_id: array of term IDs}
    doc_lengths: list[int | None]
    total_tokens: int

    # Each index owns its vocabulary. Only unused term IDs can be recycled.
    term_to_id: dict[str, int] = field(default_factory=dict)
    id_to_term: list[str | None] = field(default_factory=list)
    _free_term_ids: list[int] = field(default_factory=list, repr=False)

    @property
    def num_docs(self) -> int:
        """Return the number of active documents."""
        return len(self.doc_terms)

    @property
    def avgdl(self):
        n = self.num_docs
        return self.total_tokens / n if n else 0.0

    def _encode_terms(self, tf: dict[str, int]) -> array:
        """Encode the distinct terms of one document in first-occurrence order."""
        term_ids = array("I")
        for term in tf:
            term_id = self.term_to_id.get(term)
            if term_id is None:
                if self._free_term_ids:
                    term_id = self._free_term_ids.pop()
                    self.id_to_term[term_id] = term
                else:
                    term_id = len(self.id_to_term)
                    self.id_to_term.append(term)
                self.term_to_id[term] = term_id

            term_ids.append(term_id)
        return term_ids

    def terms_for_document(self, doc_id: int) -> Iterator[str]:
        """Decode term IDs when a document is updated or deleted."""
        for term_id in self.doc_terms[doc_id]:
            term = self.id_to_term[term_id]
            assert term is not None
            yield term

    def add_document(self, doc) -> int:
        """Index a new document and return its document ID"""
        tokens = tokenize(doc)
        tf = _count_terms(tokens)

        doc_id = len(self.doc_lengths)
        self.doc_lengths.append(len(tokens))
        self.total_tokens += len(tokens)
        self.doc_terms[doc_id] = self._encode_terms(tf)

        # Update postings for terms in the new document
        for term, freq in tf.items():
            self.postings[term][doc_id] = freq

        return doc_id

    def _remove_posting(self, term: str, doc_id: int) -> None:
        """Remove one posting and discard empty posting lists."""
        posting = self.postings[term]
        del posting[doc_id]
        if not posting:
            del self.postings[term]

            # No other document references this term ID.
            term_id = self.term_to_id.pop(term)
            self.id_to_term[term_id] = None
            self._free_term_ids.append(term_id)

    def delete_document(self, doc_id) -> bool:
        """
        Remove a document while preserving existing document IDs.
            1. delete posting(doc_id, freq) in related token
            2. keep doc_lengths list [6, None, 5, 7]
            3. del related doc_id in doc_terms(forward index)
        """
        if doc_id not in self.doc_terms:
            return False

        doc_length = self.doc_lengths[doc_id]
        assert doc_length is not None

        for term in self.terms_for_document(doc_id):
            self._remove_posting(term, doc_id)

        self.total_tokens -= doc_length
        self.doc_lengths[doc_id] = None
        del self.doc_terms[doc_id]

        return True

    def update_document(self, doc_id, new_doc) -> bool:
        """Replace an active document while preserving its ID."""
        if doc_id not in self.doc_terms:
            return False

        old_length = self.doc_lengths[doc_id]
        assert old_length is not None

        tokens = tokenize(new_doc)
        new_tf = _count_terms(tokens)

        # Remove terms that disappeared from this document.
        for term in self.terms_for_document(doc_id):
            if term not in new_tf:
                self._remove_posting(term, doc_id)

        # Write only new or changed term frequencies.
        for term, frequency in new_tf.items():
            posting = self.postings[term]
            if posting.get(doc_id) != frequency:
                posting[doc_id] = frequency

        new_length = len(tokens)
        self.total_tokens += new_length - old_length
        self.doc_lengths[doc_id] = new_length
        self.doc_terms[doc_id] = self._encode_terms(new_tf)

        return True


def build_index(docs) -> BM25Index:
    index = BM25Index(
        postings=defaultdict(dict),
        doc_terms={},
        doc_lengths=[],
        total_tokens=0,
    )

    for doc in docs:
        index.add_document(doc)
    return index

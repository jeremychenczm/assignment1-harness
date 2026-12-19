from dataclasses import dataclass
from cs329z_hw1.tokenizer import tokenize
from collections import defaultdict


@dataclass
class BM25Index:
    postings: dict[str, dict[int, int]]    # {token: {doc_id: freq}}
    doc_lengths: list[int]
    avgdl: float    # average doc length

def _count_terms(tokens) -> dict[str, int]:
    tf = defaultdict(int)
    for token in tokens:
        tf[token] += 1
    return tf

def build_index(docs) -> BM25Index:
    postings = defaultdict(dict)
    doc_lengths = []
    for doc_id, doc in enumerate(docs):
        tokens = tokenize(doc)
        doc_lengths.append(len(tokens))
        tf = _count_terms(tokens)

        for term, freq in tf.items():
            postings[term][doc_id] = freq

    avgdl = sum(doc_lengths) / len(doc_lengths) if doc_lengths else 0.0

    return BM25Index(
        postings=postings,
        doc_lengths=doc_lengths,
        avgdl=avgdl,
    )
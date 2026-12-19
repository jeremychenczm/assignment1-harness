import math
from cs329z_hw1.tokenizer import tokenize
from .index import BM25Index
from collections import defaultdict
import heapq


K1 = 1.5
B = 0.75

def search(index, query, k) -> list[tuple[int, float]]:
    """return [(doc_id, BM25_scores]"""
    # Tokenize the query and remove duplicates while preserving the original order.
    terms = dict.fromkeys(tokenize(query))

    N = index.num_docs
    avgdl = index.avgdl
    scores = defaultdict(float)

    for term in terms:
        posting = index.postings.get(term)  # term: {doc_id: freq}
        if not posting:
            continue

        # Compute IDF each term
        df = len(posting)
        idf = math.log(1+ (N - df + 0.5) / (df + 0.5))

        for doc_id, tf in posting.items():
            doc_len = index.doc_lengths[doc_id]
            assert doc_len is not None
            # Compute the BM25 contribution
            numerator = tf * (K1 + 1)
            denominator = tf + K1 *(1 - B + B * doc_len / avgdl)
            term_score = idf * numerator / denominator
            # Accumulate BM25 scores
            scores[doc_id] += term_score
    
    return heapq.nlargest(
        k,
        scores.items(),
        key=lambda item: (item[1], -item[0])
    )
        
# Assignment 1 · Building an Agent Harness

[Course overview](../README.md) · [Implementation](../cs329z_hw1/adapters.py) · [Assignment handout](../cs329z_assignment1_harness.pdf)

## 1. Email priority

Who needs to act, and how soon? An outage report addressed to the on-call engineer and a forwarded notice that service has recovered can use the same keywords. I used the recipient’s responsibility and deadline to guide the classification.

Separating parsing from classification let me test ambiguous replies offline. One [live run](../tests/test_priority.py) matched 58 of 60 labels. A single prediction moves that score by 1.7 percentage points, so I would repeat the evaluation before attributing a small gain to a prompt change.

## 2. Daily digest

A digest can mention every urgent item and still bury the action in irrelevant detail. All five days in the [live evaluation](../tests/test_daily_digest.py) passed the length, required-mention, and exclusion checks. One gap remains. A summary could name the right project while assigning the task to the wrong person. I would check ownership and deadlines next.

## 3. BM25 retrieval

I extended the assignment’s static [index](../cs329z_hw1/bm25/index.py) to support additions, edits, and deletions. The first difficulty was a lookup in the opposite direction. Search starts with a word and needs the emails containing it. Deleting one email starts with its ID and needs every word it contained.

I added a **forward index** that stores each email’s distinct term IDs. A deletion now visits only that email’s terms. An edit compares the old terms with the new frequencies and changes only the affected postings.

### How one edit changes the index

Suppose email 0 contains `budget budget review` and email 1 contains `budget forecast`. I replace email 0 with `budget forecast forecast draft`.

```mermaid
flowchart LR
    A["Term IDs 0 and 1<br/>budget, review"] -->|Decode| C["Check postings<br/>for email 0"]
    B["New text<br/>budget forecast<br/>forecast draft"] -->|Count terms| C
    C --> D["Remove<br/>review"]
    C --> E["Update<br/>budget from 2 to 1"]
    C --> F["Insert<br/>forecast × 2, draft × 1"]
```

The edit changes the ranking for `budget`, even though both emails still contain the word.

| State | Average length | Email 0 score | Email 1 score | First result |
| --- | ---: | ---: | ---: | --- |
| Before | 2.5 | 0.2447 | 0.2004 | Email 0 |
| After | 3.0 | 0.1585 | 0.2145 | Email 1 |

**Why did the untouched email move into first place?** Email 0 lost one occurrence of `budget`. Email 1 still contains it once. Its length stayed at two tokens while the average rose, so BM25 gave it a higher score. That's why I update the token count on each write and [compute scores at query time](../cs329z_hw1/bm25/search.py).

- **Document IDs stay stable.** If I delete email 0, `doc_lengths` becomes `[None, 2]`. Email 1 keeps its ID and the next email gets ID 2.
- **Term IDs can be reused.** The edit frees term ID 1 when the last posting for `review` disappears. The index reuses it for `draft`. Deleting email 0 later preserves both terms shared with email 1.

### Was the extra index worth the memory?

My first version stored a tuple of strings per email. Clearing the forward index in a separate process freed 181.63 MiB, or 53% of the index. The archive had 3,680,393 document-term pairs but only 120,125 distinct terms. I moved the strings into a shared vocabulary and packed each email's term IDs into an `array("I")` of unsigned integers.

Across 26,278 emails, retained index memory fell from **342.51 to 186.76 MiB (45.5%)**. I measured Python allocations with `tracemalloc` after loading the corpus. The trade-off is an extra decoding step on edits and deletions. For a fixed archive, I would skip it. If edits are rare and the original email is available, I would compare this design with reading and tokenizing the old email on demand.

### How I checked the result

A separate check applied **1,000 changes** in three batches. After each batch, it rebuilt the index and mapped the new IDs back to the original IDs of the surviving emails. All three comparisons matched on postings, decoded forward lists, document lengths, active document count, and total tokens.

<details>
<summary>Per-operation timings and benchmark method</summary>

The timings below come from one sequential, in-memory run on Linux with Python 3.12.16.

| Operation | Calls | Active emails afterward | Median per call | p95 per call |
| --- | ---: | ---: | ---: | ---: |
| Replace email text | 500 | 26,278 | 219 µs | 980 µs |
| Delete emails | 250 | 26,028 | 71 µs | 517 µs |
| Add the deleted emails under new IDs | 250 | 26,278 | 99 µs | 837 µs |

The check used `random.Random(329).sample(range(26278), 1250)` to pick distinct document IDs. The first 500 received the text of the next 500 in order. The final 250 were deleted, then reinserted in deletion order.

The timings cover individual calls to `update_document`, `delete_document` and `add_document` using `perf_counter_ns()`. They exclude data loading, the initial build and all verification work. The p95 figures use the nearest-rank method. The check also verified that no live term ID appeared in the free list and that deleted document IDs remained unused.

</details>

The [official BM25 suite](../tests/test_bm25.py) covers index construction and search. The encoded version passed all 18 tests, building the index in 4.5 s and averaging 6.4 ms per query in one Windows run with Python 3.12.12. Both versions achieved mean Recall@10 of 1.000 across the 17 [assignment queries](../tests/fixtures/bm25_queries.json).

### What could the benchmark miss?

Recall@10 tells me whether a relevant email appears among the first ten results. It cannot tell me whether the first result is the most useful one. I still want to test whether an older thread that repeats the query terms outranks a short reply containing the final decision.

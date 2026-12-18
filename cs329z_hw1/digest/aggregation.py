from cs329z_hw1.types import Email
from cs329z_hw1.priority.types import PriorityResult
from collections import defaultdict


# inherit from PriorityResult
class ClassifiedEmail(PriorityResult):
    email: Email

def filter_relevant(classified) -> list[ClassifiedEmail]:
    relevant = []
    for item in classified:
        if item["category"] != "ignore":
            relevant.append(item)
    return relevant

def group_by_thread(classified) -> dict[str, list[ClassifiedEmail]]:
    threads = defaultdict(list)
    for item in classified:
        email = item["email"]
        thread_id = email["thread_id"]
        threads[thread_id].append(item)
    return threads

def group_by_priority(
    threads: dict[str, list[ClassifiedEmail]],
) -> tuple[
    dict[str, list[ClassifiedEmail]],
    dict[str, list[ClassifiedEmail]]
]:
    urgent_threads = {}
    normal_threads = {}

    for thread_id, items in threads.items():
        is_urgent = False

        for item in items:
            if item["category"] == "urgent":
                is_urgent = True
                break

        if is_urgent:
            urgent_threads[thread_id] = items
        else:
            normal_threads[thread_id] = items

    return urgent_threads, normal_threads

def aggregate(
    classified: list[ClassifiedEmail],
) -> tuple[
    dict[str, list[ClassifiedEmail]],
    dict[str, list[ClassifiedEmail]]
]:
    # fileter ignore emails
    relevant = filter_relevant(classified)
    # group emails by same threads
    threads = group_by_thread(relevant)
    # group by priority
    urgent_threads, normal_threads = group_by_priority(threads)

    return urgent_threads, normal_threads
import math


def precision_at_k(retrieved_jobs, relevant_jobs, k):
    retrieved = retrieved_jobs[:k]

    if not retrieved:
        return 0.0

    relevant_count = sum(
        1 for job in retrieved
        if job in relevant_jobs
    )

    return relevant_count / len(retrieved)


def recall_at_k(retrieved_jobs, relevant_jobs, k):
    retrieved = retrieved_jobs[:k]

    if not relevant_jobs:
        return 0.0

    relevant_count = sum(
        1 for job in retrieved
        if job in relevant_jobs
    )

    return relevant_count / len(relevant_jobs)


def f1_at_k(retrieved_jobs, relevant_jobs, k):
    precision = precision_at_k(retrieved_jobs, relevant_jobs, k)
    recall = recall_at_k(retrieved_jobs, relevant_jobs, k)

    if precision + recall == 0:
        return 0.0

    return 2 * (precision * recall) / (precision + recall)


def mrr_at_k(retrieved_jobs, relevant_jobs, k):
    retrieved = retrieved_jobs[:k]

    for rank, job in enumerate(retrieved, start=1):
        if job in relevant_jobs:
            return 1 / rank

    return 0.0


def ndcg_at_k(retrieved_jobs, relevant_jobs, k):
    retrieved = retrieved_jobs[:k]

    dcg = 0.0

    for rank, job in enumerate(retrieved, start=1):
        if job in relevant_jobs:
            dcg += 1 / math.log2(rank + 1)

    ideal_count = min(len(relevant_jobs), k)

    if ideal_count == 0:
        return 0.0

    idcg = sum(
        1 / math.log2(rank + 1)
        for rank in range(1, ideal_count + 1)
    )

    return dcg / idcg

import os
import json
from typing import List, Dict, Any

import faiss
import numpy as np


class VectorStore:
    """
    FAISS-based vector store for job listings.
    """

    def __init__(
        self,
        dimension: int = 384,
        index_path: str = "app/rag/jobs.index",
        metadata_path: str = "app/rag/jobs_metadata.json"
    ):
        self.dimension = dimension
        self.index_path = index_path
        self.metadata_path = metadata_path

        self.index = faiss.IndexFlatIP(dimension)
        self.metadata: List[Dict[str, Any]] = []

        self.load()

    def add_jobs(
        self,
        embeddings: List[List[float]],
        jobs: List[Dict[str, Any]]
    ):
        if not embeddings:
            return

        if len(embeddings) != len(jobs):
            raise ValueError(
                "Number of embeddings must match number of jobs."
            )

        vectors = np.array(
            embeddings,
            dtype="float32"
        )

        self.index.add(vectors)
        self.metadata.extend(jobs)

        self.save()

    def search(
        self,
        query_embedding: List[float],
        top_k: int = 5
    ) -> List[Dict[str, Any]]:

        if self.index.ntotal == 0:
            return []

        query = np.array(
            [query_embedding],
            dtype="float32"
        )

        scores, indices = self.index.search(
            query,
            min(top_k, self.index.ntotal)
        )

        results = []

        for score, index in zip(
            scores[0],
            indices[0]
        ):
            if index < 0:
                continue

            job = self.metadata[index].copy()
            job["similarity_score"] = float(score)

            results.append(job)

        return results

    def save(self):

        directory = os.path.dirname(self.index_path)

        if directory:
            os.makedirs(
                directory,
                exist_ok=True
            )

        faiss.write_index(
            self.index,
            self.index_path
        )

        with open(
            self.metadata_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                self.metadata,
                file,
                indent=2,
                ensure_ascii=False
            )

    def load(self):

        if os.path.exists(self.index_path):

            self.index = faiss.read_index(
                self.index_path
            )

        if os.path.exists(self.metadata_path):

            with open(
                self.metadata_path,
                "r",
                encoding="utf-8"
            ) as file:

                self.metadata = json.load(file)

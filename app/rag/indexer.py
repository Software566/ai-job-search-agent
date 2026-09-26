from typing import List, Dict, Any

from app.rag.embedding_service import EmbeddingService
from app.rag.vector_store import VectorStore


class JobIndexer:
    """
    Converts job listings into embeddings
    and stores them in the FAISS vector database.
    """

    def __init__(self):
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()

    def index_jobs(
        self,
        jobs: List[Dict[str, Any]]
    ) -> int:

        if not jobs:
            return 0

        job_texts = []

        for job in jobs:

            title = str(job.get("title", ""))

            description = str(
                job.get("description", "")
            )

            skills = job.get("skills", [])

            if isinstance(skills, list):
                skills_text = " ".join(
                    str(skill)
                    for skill in skills
                )
            else:
                skills_text = str(skills)

            job_text = (
                f"Job Title: {title}\n"
                f"Description: {description}\n"
                f"Skills: {skills_text}"
            )

            job_texts.append(job_text)

        embeddings = (
            self.embedding_service.generate_embeddings(
                job_texts
            )
        )

        self.vector_store.add_jobs(
            embeddings=embeddings,
            jobs=jobs
        )

        return len(jobs)

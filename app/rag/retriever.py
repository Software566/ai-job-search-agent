from typing import List, Dict, Any, Optional

from app.rag.embedding_service import EmbeddingService
from app.rag.vector_store import VectorStore


class JobRetriever:
    """
    Retrieves the most relevant jobs using semantic similarity.
    """

    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        self.embedding_service = EmbeddingService()
        self.vector_store = VectorStore()

    def retrieve(
        self,
        resume_text: str,
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:

        if not resume_text or not resume_text.strip():
            raise ValueError(
                "Resume text cannot be empty."
            )

        query_embedding = (
            self.embedding_service.generate_embedding(
                resume_text
            )
        )

        k = (
            top_k
            if top_k is not None
            else self.top_k
        )

        return self.vector_store.search(
            query_embedding=query_embedding,
            top_k=k
        )

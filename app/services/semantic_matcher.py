from sentence_transformers import SentenceTransformer


class SemanticMatcher:
    """
    Calculate semantic similarity between
    resume text and job descriptions.
    """

    def __init__(self):
        """
        Load the embedding model.
        """

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

    def calculate_similarity(
        self,
        resume_text: str,
        job_description: str
    ) -> float:
        """
        Calculate semantic similarity between
        resume and job description.
        """

        if not resume_text or not job_description:
            return 0.0

        # Convert text into embeddings
        resume_embedding = self.model.encode(
            resume_text,
            convert_to_tensor=True
        )

        job_embedding = self.model.encode(
            job_description,
            convert_to_tensor=True
        )

        # Calculate cosine similarity
        similarity = self.model.similarity(
            resume_embedding,
            job_embedding
        )

        # Convert tensor to normal Python number
        score = float(similarity.item())

        # Convert 0-1 into 0-100
        return round(score * 100, 2)
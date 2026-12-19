import re
from collections import Counter
from math import sqrt


_TOKEN_PATTERN = re.compile(r"[a-z0-9][a-z0-9+#.]*")
_STOP_WORDS = {
    "a",
    "about",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "been",
    "by",
    "for",
    "from",
    "have",
    "in",
    "into",
    "is",
    "it",
    "of",
    "on",
    "or",
    "our",
    "that",
    "the",
    "their",
    "this",
    "to",
    "was",
    "were",
    "with",
    "you",
    "your",
}


class SemanticMatcher:
    """Calculate lightweight token similarity without loading an ML model."""

    @staticmethod
    def _features(text: str) -> Counter[tuple[str, ...]]:
        tokens = [
            token
            for token in _TOKEN_PATTERN.findall(text.lower())
            if token not in _STOP_WORDS
        ]
        features: Counter[tuple[str, ...]] = Counter(
            (token,) for token in tokens
        )
        features.update(
            {
                (left, right): 1.5
                for left, right in zip(tokens, tokens[1:])
            }
        )
        return features

    def calculate_similarity(
        self,
        resume_text: str,
        job_description: str,
    ) -> float:
        """Return cosine similarity of word and adjacent-word features, 0–100."""
        if not resume_text or not job_description:
            return 0.0

        resume_features = self._features(resume_text)
        job_features = self._features(job_description)
        if not resume_features or not job_features:
            return 0.0

        dot_product = sum(
            count * job_features.get(feature, 0)
            for feature, count in resume_features.items()
        )
        resume_norm = sqrt(sum(count * count for count in resume_features.values()))
        job_norm = sqrt(sum(count * count for count in job_features.values()))
        return round((dot_product / (resume_norm * job_norm)) * 100, 2)

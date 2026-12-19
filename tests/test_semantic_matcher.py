import unittest

from app.services.matcher import JobMatcher
from app.services.semantic_matcher import SemanticMatcher


class SemanticMatcherTests(unittest.TestCase):
    def setUp(self):
        self.matcher = SemanticMatcher()

    def test_identical_content_scores_one_hundred(self):
        score = self.matcher.calculate_similarity(
            "Python developer builds REST APIs",
            "Python developer builds REST APIs",
        )

        self.assertEqual(score, 100.0)

    def test_unrelated_content_scores_zero(self):
        score = self.matcher.calculate_similarity(
            "Python developer builds REST APIs",
            "Landscape artist paints watercolor portraits",
        )

        self.assertEqual(score, 0.0)

    def test_common_stop_words_do_not_affect_similarity(self):
        score = self.matcher.calculate_similarity(
            "Python and SQL",
            "Python with SQL",
        )

        self.assertEqual(score, 100.0)

    def test_empty_text_scores_zero(self):
        self.assertEqual(self.matcher.calculate_similarity("", "Python"), 0.0)

    def test_job_matcher_preserves_score_fields_without_loading_a_model(self):
        result = JobMatcher().match(
            candidate_skills=["python"],
            resume_text="Python API developer",
            job={
                "id": "job-1",
                "skills": ["python"],
                "description": "Python API developer",
            },
        )

        self.assertEqual(result["semantic_score"], 100.0)
        self.assertEqual(result["match_score"], 100.0)


if __name__ == "__main__":
    unittest.main()

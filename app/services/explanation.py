from typing import Dict, List

from app.services.openai_service import OpenAIService


class JobExplanationService:
    """
    Generate AI-powered explanations
    for job recommendations.
    """

    def __init__(self):
        self.openai_service = OpenAIService()

    def generate_explanation(
        self,
        candidate_skills: List[str],
        job_result: Dict
    ) -> str:
        """
        Generate an explanation for a job match.
        """

        matched_skills = job_result.get(
            "matched_skills",
            []
        )

        missing_skills = job_result.get(
            "missing_skills",
            []
        )

        score = job_result.get(
            "match_score",
            0
        )

        job_title = job_result.get(
            "title",
            "Unknown Job"
        )

        job_description = job_result.get(
            "description",
            ""
        )

        # Create AI explanation
        try:
            explanation = (
                self.openai_service.generate_explanation(
                    candidate_skills=candidate_skills,
                    job_title=job_title,
                    job_description=job_description,
                    matched_skills=matched_skills,
                    missing_skills=missing_skills
                )
            )

            return explanation

        except Exception as error:
            print(
                f"OpenAI explanation failed: {error}"
            )

            # Fallback explanation
            role = job_result.get("title", "this role")
            if score >= 80:
                return (
                    f"Strong match for {role}. "
                    "This job is worth applying for."
                )

            elif score >= 60:
                return (
                    f"Good match for {role}. "
                    "Consider applying for this role."
                )

            elif score >= 40:
                return (
                    f"Moderate match for {role}. "
                    "Consider improving the missing skills."
                )

            return (
                f"Low match for {role}. "
                "Consider targeting similar roles "
                "with fewer missing requirements."
            )
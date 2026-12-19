from typing import List,Dict
from app.services.semantic_matcher import SemanticMatcher
from typing import Dict,List



class JobExplanationService:
    """
    Generate a human-readable explanation
    for a job recommendation.
    """

    def generate_explanation(
            self,
            candidate_skills: List[str],
            job_result : Dict
    ) -> str:
        """
        Explain why the candidate matches the job.
        """

        matched = job_result.get("matched_skills",[])

        missing = job_result.get(
            "missing_skills",
            []
        )

        score = job_result.get(
            "match_score",
            0
        )

        role = job_result.get(
            "title",
            "this role"
        )

        # Build explanation
        parts = [
            f"Based on your resume, {role} is the closest job fit."
        ]

        if matched:
            matched_text = ", ".join(matched)

            parts.append(
                f"Your skills match: {matched_text}."
            )

        if missing:
            missing_text = ", ".join(missing)

            parts.append(
                f"Skills you may need to improve: "
                f"{missing_text}."
            )

        if score >= 80:
            recommendation = (
                "Strong match. This job is worth applying for."
            )

        elif score >= 60:
            recommendation = (
                "Good match. Consider applying for this role."
            )

        elif score >= 40:
            recommendation = (
                "Moderate match. You may want to "
                "improve the missing skills."
            )

        else:
            recommendation = (
                "Low match. Consider targeting roles "
                "closer to your current skill set."
            )

        parts.append(recommendation)

        return " ".join(parts)


class JobMatcher:
    """
    Match candidates with jobs using
    skills and lightweight text similarity.
    """

    def __init__(self):
        self.semantic_matcher = SemanticMatcher()
        self.explanation_service = JobExplanationService()

    def match(
        self,
        candidate_skills: List[str],
        resume_text: str,
        job: Dict
    ) -> Dict:
        """
        Calculate the overall job match score.
        """

        # Candidate skills
        candidate = {
            skill.strip().lower()
            for skill in candidate_skills
            if skill.strip()
        }

        # Job skills
        required = {
            skill.strip().lower()
            for skill in job.get("skills", [])
            if skill.strip()
        }

        # Find matching skills
        matched = sorted(
            candidate & required
        )

        # Find missing skills
        missing = sorted(
            required - candidate
        )

        # ------------------------------------------
        # Skill score
        # ------------------------------------------

        if required:
            skill_score = (
                len(matched) / len(required)
            ) * 100
        else:
            skill_score = 0

        # ------------------------------------------
        # Text similarity score
        # ------------------------------------------

        text_similarity_score = (
            self.semantic_matcher.calculate_similarity(
                resume_text,
                job.get("description", "")
            )
        )

        # ------------------------------------------
        # Final score
        # ------------------------------------------

        final_score = (
            skill_score * 0.6
            + text_similarity_score * 0.4
        )

        return {
            "job_id": job.get("id"),
            "title": job.get("title"),
            "company": job.get("company"),
            "location": job.get("location"),
            "match_score": round(final_score, 2),
            "skill_score": round(skill_score, 2),
            "semantic_score": text_similarity_score,
            "matched_skills": matched,
            "missing_skills": missing,
            "description": job.get("description"),
            "url": job.get("url")
        }
    
    

    def rank_jobs(
        self,
        candidate_skills: List[str],
        resume_text: str,
        jobs: List[Dict]
    ) -> List[Dict]:
        """
        Match and rank all jobs.
        """

        results = []

        for job in jobs:

            result = self.match(
                candidate_skills,
                resume_text,
                job
            )

            results.append(result)

        # Highest score first
        results.sort(
            key=lambda job: job["match_score"],
            reverse=True
        )

        return results
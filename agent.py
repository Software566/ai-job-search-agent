from typing import List, Dict

from app.services.job_search import JobSearchService
from app.services.matcher import JobMatcher


job_search_service = JobSearchService()
job_matcher = JobMatcher()


def infer_role_from_resume(resume_text: str) -> str:
    text = (resume_text or "").lower()
    if not text:
        return ""

    pm_keywords = [
        "product manager",
        "product management",
        "roadmap",
        "market research",
        "stakeholder management",
        "user stories",
        "requirements gathering",
        "agile",
        "scrum",
    ]

    if any(keyword in text for keyword in pm_keywords):
        return "product manager"

    if any(word in text for word in ["python", "pytorch", "tensorflow", "machine learning", "ai", "ml"]):
        return "ai engineer"

    return ""


def search_jobs(
    role: str,
    location: str,
    skills: str,
    resume_text: str = "",
    max_results: int = 10
) -> List[Dict]:
    """
    Search and rank jobs using skills
    and semantic similarity.
    """

    normalized_role = (role or "").strip()
    if not normalized_role or normalized_role.lower() in {"string", "none", "null"}:
        normalized_role = infer_role_from_resume(resume_text) or normalized_role

    candidate_skills = [
        skill.strip().lower()
        for skill in skills.split(",")
        if skill.strip()
    ]

    jobs = job_search_service.search(
        role=normalized_role,
        location=location
    )

    ranked_jobs = job_matcher.rank_jobs(
        candidate_skills=candidate_skills,
        resume_text=resume_text,
        jobs=jobs
    )

    return ranked_jobs[:max_results]
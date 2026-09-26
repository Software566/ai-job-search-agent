from typing import Dict, List


class JobIngestionService:
    """Fetch and prepare jobs for the AI Job Search Agent."""

    def __init__(self):
        self.job_api = None

    def get_jobs(
        self,
        role: str,
        location: str = "Remote",
        limit: int = 10,
    ) -> List[Dict]:
        """Return jobs from the job source."""

        # Import here to avoid circular imports.
        from app.services.job_api import JobAPI

        if self.job_api is None:
            self.job_api = JobAPI()

        jobs = self.job_api.search_jobs(
            role=role,
            location=location,
            limit=limit,
        )

        cleaned_jobs: List[Dict] = []

        for job in jobs:
            cleaned_jobs.append(
                {
                    "id": job.get("id"),
                    "title": job.get("title", ""),
                    "company": job.get("company", ""),
                    "location": job.get("location", ""),
                    "skills": job.get("skills", []),
                    "description": job.get("description", ""),
                    "url": job.get("url", ""),
                }
            )

        return cleaned_jobs

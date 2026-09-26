from typing import List, Dict


class JobSearchService:
    """
    Service responsible for searching and filtering jobs.
    """

    def __init__(self):
        """
        Initialize the job search service.
        """

        self.jobs = [
            {
                "id": 1,
                "title": "Junior Software Engineer",
                "company": "TechNova",
                "location": "Remote",
                "skills": [
                    "python",
                    "java",
                    "sql",
                    "git"
                ],
                "description": (
                    "Build backend services, write tests, "
                    "and work with APIs and databases."
                ),
                "url": "https://www.linkedin.com/jobs/"
            },
            {
                "id": 2,
                "title": "Python Developer",
                "company": "DataWorks",
                "location": "Remote",
                "skills": [
                    "python",
                    "sql",
                    "pandas",
                    "api",
                    "git"
                ],
                "description": (
                    "Develop Python applications and "
                    "data-processing services."
                ),
                "url": "https://www.linkedin.com/jobs/"
            },
            {
                "id": 3,
                "title": "Java Backend Developer",
                "company": "CloudStack",
                "location": "Bengaluru, India",
                "skills": [
                    "java",
                    "spring",
                    "sql",
                    "rest",
                    "git"
                ],
                "description": (
                    "Create scalable Java backend services "
                    "and REST APIs."
                ),
                "url": "https://www.linkedin.com/jobs/"
            },
            {
                "id": 4,
                "title": "Full Stack Developer",
                "company": "BuildLabs",
                "location": "Gurugram, India",
                "skills": [
                    "java",
                    "python",
                    "javascript",
                    "sql",
                    "react"
                ],
                "description": (
                    "Work across frontend and backend "
                    "systems in a product team."
                ),
                "url": "https://www.linkedin.com/jobs/"
            },
            {
                "id": 5,
                "title": "Java Backend Developer",
                "company": "CloudStack",
                "location": "Remote",
                "skills": [
                    "java",
                    "spring",
                    "sql",
                    "rest api",
                    "git",
                    "microservices"
                ],
                "description": (
                    "Build scalable backend services and REST APIs."
                ),
                "url": "https://www.linkedin.com/jobs/"
            },
            {
                "id": 6,
                "title": "Product Manager",
                "company": "NorthStar",
                "location": "Remote",
                "skills": [
                    "product management",
                    "roadmap",
                    "market research",
                    "agile",
                    "sql",
                    "jira",
                    "user stories"
                ],
                "description": (
                    "Own the product roadmap, define requirements, "
                    "prioritize features, and collaborate with cross-functional teams."
                ),
                "url": "https://www.linkedin.com/jobs/"
            },
            {
                "id": 7,
                "title": "Project Manager",
                "company": "Nexa Labs",
                "location": "Remote",
                "skills": [
                    "project management",
                    "stakeholder management",
                    "agile",
                    "jira",
                    "analytics",
                    "sql"
                ],
                "description": (
                    "Coordinate product and engineering teams, manage delivery, "
                    "and track project progress with clear milestones."
                ),
                "url": "https://www.linkedin.com/jobs/"
            }
        ]

    def search(
        self,
        role: str,
        location: str
    ) -> List[Dict]:
        """
        Search jobs based on role and location.
        """

        role = role.lower().strip()
        location = location.lower().strip()

        results = []

        for job in self.jobs:

            title = job["title"].lower()
            job_location = job["location"].lower()

            role_match = (
                not role
                or role in title
                or any(
                    word in title
                    for word in role.split()
                )
            )

            location_match = (
                not location
                or location == "remote"
                and "remote" in job_location
                or location in job_location
            )

            if role_match and location_match:
                results.append(job.copy())

        return results

    def get_all_jobs(self) -> List[Dict]:
        """
        Return all available jobs.
        """

        return [
            job.copy()
            for job in self.jobs
        ]

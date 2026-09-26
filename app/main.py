import json
from pathlib import Path
from typing import Any, List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from evaluation.metrics import (
    f1_at_k,
    mrr_at_k,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)
from app.services.job_ingestion import JobIngestionService
from app.services.resume_parser import ResumeParser
from app.services.skill_extractor import SkillExtractor
from app.services.matcher import JobMatcher


def infer_role_from_resume(resume_text: str) -> str:
    """Infer a likely job role from the resume content."""
    text = (resume_text or "").lower()
    if not text:
        return ""

    product_keywords = [
        "product manager",
        "product management",
        "roadmap",
        "customer discovery",
        "market research",
        "stakeholder management",
        "user stories",
        "requirements gathering",
        "agile",
        "scrum",
        "go-to-market",
        "growth",
        "feature prioritization",
    ]

    for keyword in product_keywords:
        if keyword in text:
            return "product manager"

    if any(
        word in text
        for word in [
            "cybersecurity",
            "information security",
            "penetration testing",
            "incident response",
            "security analyst",
        ]
    ):
        return "cybersecurity"

    if any(
        word in text
        for word in [
            "mobile developer",
            "mobile development",
            "android",
            "ios developer",
            "kotlin",
            "swift",
            "flutter",
            "react native",
        ]
    ):
        return "mobile developer"

    if any(word in text for word in ["python", "pytorch", "tensorflow", "machine learning", "ai engineer", "ml engineer"]):
        return "ai engineer"

    if any(word in text for word in ["java", "spring", "backend", "api", "microservices"]):
        return "backend developer"

    return ""


def parse_relevant_jobs(raw_relevant_jobs: Optional[str]) -> List[str]:
    """Parse relevant job ids from a JSON list or comma-separated string."""
    if raw_relevant_jobs is None:
        return []

    raw_value = raw_relevant_jobs.strip()
    if not raw_value:
        return []

    try:
        parsed = json.loads(raw_value)
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
    except json.JSONDecodeError:
        pass

    return [
        item.strip()
        for item in raw_value.split(",")
        if item.strip()
    ]


def calculate_resume_metrics(
    retrieved_jobs: List[str],
    relevant_jobs: List[str],
    k: int = 5,
) -> dict[str, Any]:
    """Compute ranking metrics for a single resume evaluation."""
    retrieved = list(retrieved_jobs)[:k]
    relevant = list(relevant_jobs)

    if not relevant:
        return {
            "precision_at_k": 0.0,
            "recall_at_k": 0.0,
            "f1_at_k": 0.0,
            "mrr_at_k": 0.0,
            "ndcg_at_k": 0.0,
        }

    precision = precision_at_k(retrieved, relevant, k)
    recall = recall_at_k(retrieved, relevant, k)
    f1 = f1_at_k(retrieved, relevant, k)
    mrr = mrr_at_k(retrieved, relevant, k)
    ndcg = ndcg_at_k(retrieved, relevant, k)

    return {
        "precision_at_k": round(precision, 4),
        "recall_at_k": round(recall, 4),
        "f1_at_k": round(f1, 4),
        "mrr_at_k": round(mrr, 4),
        "ndcg_at_k": round(ndcg, 4),
    }


def infer_relevant_job_ids(
    jobs: List[dict[str, Any]],
    role: str,
) -> List[str]:
    """Create automatic weak labels from the inferred role.

    These labels make the upload flow usable without editing a dataset.
    For research-grade metrics, replace them with human-reviewed labels.
    """
    role_terms = {
        "ai engineer": ["ai", "machine learning", "ml", "data scientist"],
        "backend developer": ["backend", "software engineer", "full stack"],
        "product manager": ["product manager", "project manager"],
        "cybersecurity": ["cybersecurity", "security"],
        "mobile developer": ["mobile", "android", "ios"],
    }
    terms = role_terms.get(role.lower(), [word for word in role.lower().split() if len(word) > 2])

    relevant = []
    for job in jobs:
        job_id = job.get("job_id", job.get("id", ""))
        searchable = " ".join(
            [
                str(job_id),
                str(job.get("title", "")),
                str(job.get("description", "")),
                " ".join(str(skill) for skill in job.get("skills", [])),
            ]
        ).lower()
        if any(term in searchable for term in terms):
            relevant.append(str(job_id))

    return [job_id for job_id in relevant if job_id]


def build_upload_evaluation(
    ranked_jobs: List[dict[str, Any]],
    role: str,
    k: int,
) -> dict[str, Any]:
    """Return automatic evaluation metrics for a resume upload."""
    retrieved_job_ids = [
        str(job.get("job_id", "")).strip()
        for job in ranked_jobs
        if str(job.get("job_id", "")).strip()
    ]
    relevant_job_ids = infer_relevant_job_ids(ranked_jobs, role)

    if not relevant_job_ids:
        return {
            "status": "unavailable",
            "message": "No role-matched jobs were found for automatic evaluation.",
            "relevant_jobs": [],
        }

    metrics = calculate_resume_metrics(
        retrieved_job_ids,
        relevant_job_ids,
        k,
    )
    return {
        "status": "estimated",
        "label_source": "role matching; human labels are recommended",
        "relevant_jobs": relevant_job_ids,
        **metrics,
    }


app = FastAPI(
    title="AI Job Search Agent",
    description="AI-powered job search and resume matching system",
    version="1.0.0",
)


class JobSearchRequest(BaseModel):
    role: str
    location: str = "Remote"
    limit: int = 10
    skills: Optional[List[str]] = None


@app.get("/")
def home():
    return {
        "message": "AI Job Search Agent is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/api/jobs/search")
async def search_jobs(
    role: str = Form(""),
    location: str = Form("Remote"),
    limit: int = Form(10),
    resume: UploadFile = File(...),
):
    try:
        resume_bytes = await resume.read()

        parser = ResumeParser()
        resume_text = parser.extract_text(resume_bytes)

        normalized_role = (role or "").strip()
        if not normalized_role or normalized_role.lower() in {"string", "none", "null"}:
            normalized_role = infer_role_from_resume(resume_text) or "product manager"

        skill_extractor = SkillExtractor()
        candidate_skills = skill_extractor.extract_skills(
            resume_text
        )

        ingestion = JobIngestionService()

        jobs = ingestion.get_jobs(
            role=normalized_role,
            location=location,
            limit=limit,
        )

        matcher = JobMatcher()

        ranked_jobs = matcher.rank_jobs(
            candidate_skills=candidate_skills,
            resume_text=resume_text,
            jobs=jobs,
        )

        evaluation = build_upload_evaluation(
            ranked_jobs,
            normalized_role,
            min(limit, 5),
        )

        return {
            "role": normalized_role,
            "location": location,
            "resume_filename": resume.filename,
            "candidate_skills": candidate_skills,
            "count": len(ranked_jobs),
            "jobs": ranked_jobs,
            "evaluation": evaluation,
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@app.post("/api/resume/evaluate", include_in_schema=False)
@app.post("/api/jobs/evaluate", include_in_schema=False)
async def evaluate_resume(
    role: str = Form(""),
    location: str = Form("Remote"),
    limit: int = Form(10),
    k: int = Form(5),
    relevant_jobs: str = Form(""),
    resume: UploadFile = File(...),
):
    """Evaluate an uploaded resume without requiring a query ID."""
    try:
        resume_bytes = await resume.read()

        parser = ResumeParser()
        resume_text = parser.extract_text(resume_bytes)

        normalized_role = (role or "").strip()
        if not normalized_role or normalized_role.lower() in {"string", "none", "null"}:
            normalized_role = infer_role_from_resume(resume_text) or "product manager"

        skill_extractor = SkillExtractor()
        candidate_skills = skill_extractor.extract_skills(resume_text)

        ingestion = JobIngestionService()
        jobs = ingestion.get_jobs(
            role=normalized_role,
            location=location,
            limit=limit,
        )

        matcher = JobMatcher()
        ranked_jobs = matcher.rank_jobs(
            candidate_skills=candidate_skills,
            resume_text=resume_text,
            jobs=jobs,
        )

        relevant = parse_relevant_jobs(relevant_jobs)
        if relevant:
            retrieved_job_ids = [
                str(job.get("job_id")).strip()
                for job in ranked_jobs[:k]
                if str(job.get("job_id", "")).strip()
            ]
            evaluation = {
                "status": "labeled",
                "label_source": "user-provided relevant_jobs",
                "relevant_jobs": relevant,
                **calculate_resume_metrics(retrieved_job_ids, relevant, k),
            }
        else:
            evaluation = build_upload_evaluation(
                ranked_jobs,
                normalized_role,
                k,
            )

        return {
            "role": normalized_role,
            "location": location,
            "resume_filename": resume.filename,
            "candidate_skills": candidate_skills,
            "count": len(ranked_jobs),
            "k": k,
            "jobs": ranked_jobs,
            "evaluation": evaluation,
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


# ==================================================
# Evaluation Metrics
# ==================================================

@app.get("/api/evaluation", include_in_schema=False)
def evaluation(query_id: Optional[str] = None):

    dataset_path = Path(__file__).resolve().parent.parent / "evaluation" / "dataset.json"

    if not dataset_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Evaluation dataset not found."
        )

    try:
        with open(
            dataset_path,
            "r",
            encoding="utf-8"
        ) as file:
            dataset = json.load(file)

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Evaluation dataset contains invalid JSON."
        )

    if not isinstance(dataset, list):
        raise HTTPException(
            status_code=400,
            detail="Evaluation dataset must be a JSON array."
        )

    k = 5

    precision_scores = []
    recall_scores = []
    f1_scores = []
    mrr_scores = []
    ndcg_scores = []
    per_sample_metrics = []

    for item in dataset:

        relevant_jobs = item.get("relevant_jobs", [])
        retrieved_jobs = item.get("retrieved_jobs", [])

        precision = precision_at_k(
            retrieved_jobs,
            relevant_jobs,
            k
        )
        recall = recall_at_k(
            retrieved_jobs,
            relevant_jobs,
            k
        )
        f1 = f1_at_k(
            retrieved_jobs,
            relevant_jobs,
            k
        )
        mrr = mrr_at_k(
            retrieved_jobs,
            relevant_jobs,
            k
        )
        ndcg = ndcg_at_k(
            retrieved_jobs,
            relevant_jobs,
            k
        )

        precision_scores.append(precision)
        recall_scores.append(recall)
        f1_scores.append(f1)
        mrr_scores.append(mrr)
        ndcg_scores.append(ndcg)

        per_sample_metrics.append({
            "query_id": item.get("query_id", "unknown"),
            "precision_at_5": round(precision, 4),
            "recall_at_5": round(recall, 4),
            "f1_at_5": round(f1, 4),
            "mrr_at_5": round(mrr, 4),
            "ndcg_at_5": round(ndcg, 4),
        })

    sample_count = len(dataset)

    if sample_count == 0:
        return {
            "evaluation": "AI Job Search Agent",
            "samples": 0,
            "k": k,
            "precision_at_5": 0.0,
            "recall_at_5": 0.0,
            "f1_at_5": 0.0,
            "mrr_at_5": 0.0,
            "ndcg_at_5": 0.0,
        }

    normalized_query_id = query_id.strip() if query_id is not None else None

    if normalized_query_id is not None:
        selected_sample = next(
            (
                sample
                for sample in per_sample_metrics
                if sample["query_id"] == normalized_query_id
            ),
            None,
        )

        if selected_sample is None:
            raise HTTPException(
                status_code=404,
                detail=(
                    f"Evaluation sample '{normalized_query_id}' was not found. "
                    f"Available samples: "
                    f"{', '.join(sample['query_id'] for sample in per_sample_metrics)}"
                ),
            )

        return {
            "evaluation": "AI Job Search Agent",
            "query_id": normalized_query_id,
            "samples": 1,
            "k": k,
            **{
                key: value
                for key, value in selected_sample.items()
                if key != "query_id"
            },
        }

    return {
        "evaluation": "AI Job Search Agent",
        "samples": sample_count,
        "k": k,
        "precision_at_5": round(
            sum(precision_scores) / sample_count,
            4
        ),
        "recall_at_5": round(
            sum(recall_scores) / sample_count,
            4
        ),
        "f1_at_5": round(
            sum(f1_scores) / sample_count,
            4
        ),
        "mrr_at_5": round(
            sum(mrr_scores) / sample_count,
            4
        ),
        "ndcg_at_5": round(
            sum(ndcg_scores) / sample_count,
            4
        ),
        "per_sample": per_sample_metrics,
    }

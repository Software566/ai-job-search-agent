# AI Job Search Agent

**An AI-powered job recommendation system that reads a resume, finds relevant
jobs, ranks them, and shows the skills behind each match.**

**Python · FastAPI · Sentence Transformers · FAISS · Semantic Search · Ranking Evaluation**

---

## 🚀 Overview

The AI Job Search Agent helps candidates find jobs that fit their experience.
Upload a PDF resume, choose a role and location if you wish, and receive a
ranked list of jobs.

The system combines:

- **Resume parsing** — extracts text from PDF resumes.
- **Skill extraction** — finds technical and professional skills.
- **Role inference** — suggests a role when one is not provided.
- **Lightweight text matching** — compares resume and job-description terms
  without loading a large model in the API process.
- **Hybrid ranking** — combines skill match and text similarity.
- **Match details** — shows matched and missing skills for each job.
- **Evaluation** — measures the quality of ranked results.

> **Note:** The main API ranks jobs with the hybrid matcher. FAISS indexing and
> retrieval are also included as separate components for semantic search; they
> are not currently part of the main resume-search request flow.

---

## 🧠 How It Works

```mermaid
flowchart TD
    A[Resume PDF] --> B[Extract text with pypdf]
    B --> C[Find skills]
    B --> D[Infer role if not provided]
    C --> E[Search jobs by role and location]
    D --> E
    E --> F[Calculate skill match]
    E --> G[Calculate lightweight text similarity]
    F --> H[Combine scores: 60% skills + 40% text similarity]
    G --> H
    H --> I[Sort jobs by match score]
    I --> J[Return jobs with scores and matched/missing skills]
```

---

## 🏗️ System Architecture

The diagram below shows the main API request path. The FAISS retrieval
components and evaluation pipeline are supporting paths.

```mermaid
flowchart TD
    U[Client / User<br/>Resume and search preferences]
    API[FastAPI<br/>Search and evaluation endpoints]
    PARSE[ResumeParser<br/>PDF to text]
    SKILLS[SkillExtractor<br/>Resume skills]
    ROLE[Role inference<br/>When role is not provided]
    INGEST[JobIngestionService]
    SOURCE[JobAPI<br/>Configured provider or demo jobs]
    MATCH[JobMatcher]
    SKILL_SCORE[Skill score<br/>60%]
    SEMANTIC[SemanticMatcher<br/>40%]
    RESULT[Ranked jobs<br/>Scores and match details]

    U --> API
    API --> PARSE
    PARSE --> SKILLS
    PARSE --> ROLE
    ROLE --> INGEST
    API --> INGEST
    INGEST --> SOURCE
    SKILLS --> MATCH
    PARSE --> MATCH
    SOURCE --> MATCH
    MATCH --> SKILL_SCORE
    MATCH --> SEMANTIC
    SKILL_SCORE --> RESULT
    SEMANTIC --> RESULT

    subgraph VECTOR["Optional FAISS semantic-retrieval components"]
        INDEXER[JobIndexer]
        EMBED[EmbeddingService]
        STORE[FAISS VectorStore]
        RETRIEVE[JobRetriever]
        INDEXER --> EMBED --> STORE
        RETRIEVE --> EMBED
    end

    SOURCE -.-> INDEXER
    PARSE -.-> RETRIEVE

    DATA[Evaluation dataset] --> METRICS[Precision, Recall, F1, MRR, NDCG]
    API -.-> METRICS
```

### Main request flow

1. The API receives a PDF resume and optional search preferences.
2. The resume parser extracts its text.
3. The skill extractor identifies skills; the application infers a role if
   needed.
4. The job service retrieves and standardizes job listings.
5. The matcher scores jobs using skills and lightweight text similarity.
6. The API returns jobs sorted by match score, with matched and missing skills.

### Component responsibilities

| Component | Responsibility |
| --- | --- |
| FastAPI | Receives requests and returns results |
| ResumeParser | Extracts text from PDF resumes |
| SkillExtractor | Finds known skills in resume text |
| Role inference | Suggests a role when the user does not provide one |
| JobIngestionService | Requests and standardizes job listings |
| JobAPI | Uses a configured provider or returns demo jobs |
| JobMatcher | Scores and ranks jobs |
| SemanticMatcher | Compares resume and job-description terms using cosine similarity |
| FAISS VectorStore | Stores and searches job vectors in the optional retrieval path |
| Evaluation module | Calculates ranking metrics |

---

## ⚙️ Ranking Algorithm

Each job is scored using skills and lightweight text similarity:

```text
Skill score
    = matched required skills / total required skills

Text similarity score (returned as `semantic_score` for API compatibility)
    = cosine similarity of resume and job-description terms and adjacent terms

Match score
    = 0.60 × skill score
    + 0.40 × semantic score
```

The scores use the same 0–100 scale in the application. Jobs are sorted from
the highest match score to the lowest.

Each ranked job includes:

- Job title, company, location, description, and URL
- Overall match score
- Skill score and semantic score
- Matched skills
- Missing skills

---

## 📊 Evaluation

The project includes an evaluation dataset and ranking metrics. The reported
evaluation results are:

| Metric | Score | What it measures |
| --- | ---: | --- |
| Precision@5 | **0.60** | How many of the top five jobs are relevant |
| Recall@5 | **1.00** | How many relevant jobs appear in the top five |
| F1@5 | **0.74** | Combined measure of precision and recall |
| MRR@5 | **0.93** | How early the first relevant job appears |
| NDCG@5 | **0.94** | How well relevant jobs are ordered near the top |

> I evaluated my AI Job Search Agent as a ranking system. On my evaluation set, it achieved Precision@5 of 0.60, Recall@5 of 1.00, F1@5 of 0.74, MRR@5 of 0.93, and NDCG@5 of 0.94. These metrics evaluate both whether relevant jobs are retrieved and whether they are ranked near the top.

Evaluation examples are stored in [`evaluation/dataset.json`](evaluation/dataset.json).
The `/api/evaluation` endpoint returns aggregate results or results for one
query.

**Evaluation note:** The bundled dataset is small. Resume-upload evaluations
may use role-based estimated labels; larger human-reviewed datasets are
recommended for production benchmarking.

---

## 🛠️ Tech Stack

| Area | Technology |
| --- | --- |
| Language | Python |
| API | FastAPI, Uvicorn |
| Frontend | Streamlit |
| PDF processing | pypdf |
| Text embeddings | Sentence Transformers |
| Vector search | FAISS |
| Request validation | Pydantic |
| Configuration | python-dotenv |
| Evaluation | Precision, Recall, F1, MRR, NDCG |

---

## 📁 Project Structure

```text
ai-job-search-agent/
├── agent.py
├── tools.py
├── app/
│   ├── main.py
│   ├── services/
│   │   ├── resume_parser.py
│   │   ├── skill_extractor.py
│   │   ├── job_ingestion.py
│   │   ├── job_api.py
│   │   ├── matcher.py
│   │   └── semantic_matcher.py
│   ├── rag/
│   │   ├── embedding_service.py
│   │   ├── indexer.py
│   │   ├── retriever.py
│   │   └── vector_store.py
│   └── database/
├── evaluation/
│   ├── dataset.json
│   ├── metrics.py
│   └── evaluate.py
├── streamlit_app.py
├── requirements.txt
├── README.md
└── readme.mnd
```

---

## 🔌 API

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Service status |
| `GET` | `/health` | Health check |
| `POST` | `/api/jobs/search` | Resume-based job search |
| `POST` | `/api/resume/evaluate` | Search and evaluate an uploaded resume |
| `POST` | `/api/jobs/evaluate` | Alias for resume evaluation |
| `GET` | `/api/evaluation` | Evaluation results |
| `GET` | `/docs` | Interactive Swagger documentation |

### Search request

Send `multipart/form-data` to `/api/jobs/search`:

| Field | Required | Default |
| --- | --- | --- |
| `resume` | Yes | — |
| `role` | No | Inferred from resume when blank |
| `location` | No | `Remote` |
| `limit` | No | `10` |

Example:

```bash
curl -X POST "http://127.0.0.1:8000/api/jobs/search" \
  -F "resume=@./resume.pdf" \
  -F "role=" \
  -F "location=Remote" \
  -F "limit=5"
```

---

## ▶️ Run Locally

### 1. Create a virtual environment

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start the API

In one terminal:

```bash
uvicorn app.main:app --reload
```

### 4. Start the Streamlit frontend

In another terminal:

```bash
streamlit run streamlit_app.py
```

Open the frontend at `http://localhost:8501`. It connects to the API at
`http://127.0.0.1:8000` by default. To use a different API host, set
`JOB_SEARCH_API_URL` before starting Streamlit.

For a hosted frontend, set `JOB_SEARCH_API_URL` in the hosting provider's
environment settings to the publicly reachable FastAPI URL. In Streamlit
Community Cloud, add it under **App settings → Secrets**:

```toml
JOB_SEARCH_API_URL = "https://<your-api-service>.onrender.com"
```

The `render.yaml` file can be used to create the FastAPI web service on Render.
After deploying it, copy its public URL into the Streamlit secret above.
`127.0.0.1` only works when both services run on the same machine. Without a
configured job provider, the API returns demo listings. Before accepting public
resumes, configure HTTPS, a privacy notice, and appropriate access and
rate-limit controls for the API.

The API is available at `http://127.0.0.1:8000`, and its interactive documentation is at
[`http://127.0.0.1:8000/docs`](http://127.0.0.1:8000/docs).

The main search endpoint uses lightweight text matching and does not load the
sentence-embedding model. The separate FAISS/RAG components still use that
model and may require more memory if enabled.

---

## 🔐 Configuration

To use an external job API, set its URL and key in a local `.env` file:

```env
JOB_API_URL=https://your-job-provider.example/api
JOB_API_KEY=your_key_here
```

When `JOB_API_URL` is not set, the application uses built-in demo job listings.
Do not commit `.env` files, API keys, resumes, or other sensitive data.

---

## ⚠️ Current Limitations

- The default job source is a small demo catalog; an external provider must be
  configured for live listings.
- The FAISS retrieval pipeline is available in the project but is separate
  from the main API ranking flow.
- The evaluation dataset is small, and some upload labels are estimates.
- The skill/semantic weighting is fixed at 60%/40%.
- Production authentication, rate limiting, and persistent candidate storage
  are not implemented.

---

## 🔮 Future Improvements

- Integrate a compliant live job provider.
- Connect semantic retrieval to the main search flow when appropriate.
- Add PostgreSQL and vector search for persistent, larger datasets.
- Add authentication, rate limiting, automated tests, and CI/CD.
- Expand evaluation with human-reviewed relevance labels.
- Learn ranking weights from candidate feedback.
- Monitor ranking quality and fairness over time.

---

## 🔒 Privacy

Resumes may contain personal information. A production deployment should use
encryption, access controls, secure file handling, limited data retention,
explicit user consent, and secure deletion.

---

## 📄 License

No license has been selected yet. Add an appropriate open-source license
before publicly distributing the project.

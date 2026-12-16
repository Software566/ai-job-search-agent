from fastapi import FastAPI


app = FastAPI(
    title="AI Code Review Agent",
    description="Scaffold for an AI-powered code review service.",
    version="0.1.0",
)


@app.get("/")
def home():
    return {"message": "AI Code Review Agent is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}

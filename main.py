"""
CodeReviewAgent - Main FastAPI Application
Multi-agent code review system entry point.
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import os

from orchestrator import Orchestrator

app = FastAPI(
    title="CodeReviewAgent",
    description="Multi-agent code review system",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = Orchestrator()


class CodeRequest(BaseModel):
    code: str
    language: Optional[str] = "python"


class AnalysisResponse(BaseModel):
    success: bool
    summary: str
    agents: dict
    metrics: dict


@app.get("/")
async def root():
    """Serve frontend index.html"""
    frontend_path = os.path.join(os.path.dirname(__file__), "frontend", "index.html")
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    return {"message": "CodeReviewAgent API", "docs": "/docs"}


@app.get("/health")
async def health():
    return {"status": "ok", "service": "code-review-agent"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_code(request: CodeRequest):
    """
    Analyze code using multi-agent system.
    Returns comprehensive review from 4 specialized agents.
    """
    if not request.code or len(request.code.strip()) == 0:
        raise HTTPException(status_code=400, detail="Code cannot be empty")

    if len(request.code) > 50000:
        raise HTTPException(status_code=413, detail="Code too large (max 50KB)")

    try:
        result = await orchestrator.analyze(request.code, request.language)
        return AnalysisResponse(
            success=True,
            summary=result["summary"],
            agents=result["agents"],
            metrics=result["metrics"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


frontend_dir = os.path.join(os.path.dirname(__file__), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)

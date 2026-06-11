import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

import config
from src.ingestion.github_client import fetch_pr_diff
from src.rag.retriever import retrieve_relevant_standards
from src.review.analyzer import analyze_hunk
from src.review.models import ReviewReport

app = FastAPI(title="Code Review Assistant API")


class ReviewRequest(BaseModel):
    repo: str          # e.g. "org/repo"
    pr_number: int
    max_hunks: int = 20  # safety limit


@app.post("/review")
def review_pr(req: ReviewRequest) -> ReviewReport:
    start = time.perf_counter()
    hunks = fetch_pr_diff(req.repo, req.pr_number, config.GITHUB_TOKEN)[: req.max_hunks]
    if not hunks:
        raise HTTPException(422, "No reviewable hunks found in this PR")
    issues = []
    for hunk in hunks:
        standards = retrieve_relevant_standards("\n".join(hunk.added_lines))
        issues.extend(analyze_hunk(hunk, standards))
    print(f"review_complete pr={req.repo}#{req.pr_number} issues={len(issues)} "
          f"duration_ms={int((time.perf_counter() - start) * 1000)}")
    return ReviewReport(pr=f"{req.repo}#{req.pr_number}", issues=issues)

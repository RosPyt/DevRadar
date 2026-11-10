"""DevRadar API and web application."""
import re
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.app.services.database import initialize_database, list_analyses, save_analysis
from backend.app.services.github_client import GitHubAPIError, fetch_profile_and_repositories
from backend.app.services.scoring import calculate_portfolio_score

STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Prepare persistent storage before accepting requests."""
    initialize_database()
    yield


app = FastAPI(
    title="DevRadar API",
    description="An explainable analyzer for public GitHub portfolios.",
    version="1.0.0",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class PortfolioAnalysis(BaseModel):
    id: int | None = None
    username: str
    name: str | None
    avatar_url: str
    profile_url: str
    public_repositories: int
    followers: int
    score: int
    grade: str
    signals: dict[str, int]
    recommendations: list[str]
    created_at: str | None = None


@app.get("/", include_in_schema=False)
async def dashboard() -> FileResponse:
    """Serve the single-page dashboard."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Return a lightweight status response."""
    return {"status": "ok", "service": "DevRadar API"}


@app.get("/api/analyze/{username}", response_model=PortfolioAnalysis)
async def analyze_portfolio(username: str) -> PortfolioAnalysis:
    """Analyze a public GitHub profile and save the result."""
    clean_username = username.strip()
    valid_username = re.fullmatch(
        r"[A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38}",
        clean_username,
    )
    if not valid_username:
        raise HTTPException(
            status_code=422,
            detail="Enter a valid GitHub username (letters, numbers and single hyphens only).",
        )

    try:
        profile, repositories = await fetch_profile_and_repositories(clean_username)
    except GitHubAPIError as exc:
        status_code = 404 if "not found" in str(exc).lower() else 503
        raise HTTPException(status_code=status_code, detail=str(exc)) from exc

    analysis = {
        "username": profile["login"],
        "name": profile.get("name"),
        "avatar_url": profile["avatar_url"],
        "profile_url": profile["html_url"],
        "public_repositories": profile["public_repos"],
        "followers": profile["followers"],
        **calculate_portfolio_score(repositories),
    }
    analysis_id = save_analysis(analysis)
    return PortfolioAnalysis(id=analysis_id, **analysis)


@app.get("/api/history", response_model=list[PortfolioAnalysis])
async def analysis_history(limit: int = Query(default=10, ge=1, le=50)):
    """Return the most recent saved portfolio analyses."""
    return list_analyses(limit)

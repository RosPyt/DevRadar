"""DevRadar API application."""
import re

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.app.services.github_client import GitHubAPIError, fetch_profile_and_repositories
from backend.app.services.scoring import calculate_portfolio_score

app = FastAPI(
    title="DevRadar API",
    description="An explainable analyzer for public GitHub portfolios.",
    version="0.1.0",
)


class PortfolioAnalysis(BaseModel):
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


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Return a lightweight status response."""
    return {"status": "ok", "service": "DevRadar API"}


@app.get("/api/analyze/{username}", response_model=PortfolioAnalysis)
async def analyze_portfolio(username: str) -> PortfolioAnalysis:
    """Analyze a public GitHub profile and its repositories."""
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

    score_data = calculate_portfolio_score(repositories)
    return PortfolioAnalysis(
        username=profile["login"],
        name=profile.get("name"),
        avatar_url=profile["avatar_url"],
        profile_url=profile["html_url"],
        public_repositories=profile["public_repos"],
        followers=profile["followers"],
        **score_data,
    )

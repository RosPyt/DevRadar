"""Small asynchronous client for the public GitHub REST API."""
from typing import Any

import httpx

GITHUB_API = "https://api.github.com"


class GitHubAPIError(Exception):
    """Raised when GitHub returns an error or cannot be reached."""


async def fetch_profile_and_repositories(username: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Fetch a public GitHub profile and up to 30 public repositories."""
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "DevRadar-Portfolio-Analyzer",
    }

    async with httpx.AsyncClient(base_url=GITHUB_API, headers=headers, timeout=15.0) as client:
        try:
            profile_response = await client.get(f"/users/{username}")
            if profile_response.status_code == 404:
                raise GitHubAPIError("GitHub user was not found.")
            profile_response.raise_for_status()

            repositories_response = await client.get(
                f"/users/{username}/repos",
                params={"per_page": 30, "sort": "updated", "type": "owner"},
            )
            repositories_response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 403:
                raise GitHubAPIError("GitHub API rate limit reached. Please try again later.") from exc
            raise GitHubAPIError("GitHub returned an unexpected response.") from exc
        except httpx.RequestError as exc:
            raise GitHubAPIError("Could not connect to GitHub. Check your connection.") from exc

    return profile_response.json(), repositories_response.json()

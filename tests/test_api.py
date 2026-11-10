from fastapi.testclient import TestClient

from backend.app import main

client = TestClient(main.app)


def test_health_endpoint_returns_ok():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "DevRadar API"}


def test_analyze_endpoint_returns_portfolio_report(monkeypatch):
    async def fake_fetch(username):
        assert username == "octocat"
        profile = {
            "login": "octocat",
            "name": "The Octocat",
            "avatar_url": "https://example.com/avatar.png",
            "html_url": "https://github.com/octocat",
            "public_repos": 2,
            "followers": 10,
        }
        repositories = [
            {"description": "Demo project", "license": {"key": "mit"}, "topics": ["python"]}
        ]
        return profile, repositories

    monkeypatch.setattr(main, "fetch_profile_and_repositories", fake_fetch)

    response = client.get("/api/analyze/octocat")

    assert response.status_code == 200
    data = response.json()
    assert data["username"] == "octocat"
    assert data["score"] == 100
    assert data["grade"] == "Excellent"
    assert data["public_repositories"] == 2


def test_analyze_endpoint_rejects_invalid_username():
    response = client.get("/api/analyze/-invalid-")

    assert response.status_code == 422


def test_analyze_endpoint_returns_404_for_unknown_user(monkeypatch):
    async def fake_fetch(username):
        raise main.GitHubAPIError("GitHub user was not found.")

    monkeypatch.setattr(main, "fetch_profile_and_repositories", fake_fetch)

    response = client.get("/api/analyze/no-such-user")

    assert response.status_code == 404
    assert response.json()["detail"] == "GitHub user was not found."


def test_analyze_endpoint_returns_503_when_github_is_unavailable(monkeypatch):
    async def fake_fetch(username):
        raise main.GitHubAPIError("Could not connect to GitHub. Check your connection.")

    monkeypatch.setattr(main, "fetch_profile_and_repositories", fake_fetch)

    response = client.get("/api/analyze/octocat")

    assert response.status_code == 503



def test_dashboard_route_serves_html():
    response = client.get("/")

    assert response.status_code == 200
    assert "DevRadar" in response.text
    assert 'id="search-form"' in response.text


def test_history_endpoint_returns_empty_list_when_no_analyses(monkeypatch, tmp_path):
    monkeypatch.setenv("DEVRADAR_DATABASE_PATH", str(tmp_path / "history.db"))

    response = client.get("/api/history")

    assert response.status_code == 200
    assert response.json() == []


def test_history_endpoint_validates_limit():
    response = client.get("/api/history?limit=100")

    assert response.status_code == 422

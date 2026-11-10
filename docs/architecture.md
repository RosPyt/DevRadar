# Architecture

DevRadar is a small, single-service application. FastAPI serves both the JSON API and the browser dashboard.

## Request flow

1. A visitor enters a GitHub username in the dashboard.
2. The browser sends `GET /api/analyze/{username}`.
3. FastAPI validates the username before making an external request.
4. The GitHub client retrieves the public profile and up to 30 recently updated repositories.
5. The scoring service calculates three metadata signals and produces recommendations.
6. The database service stores the report in SQLite.
7. FastAPI returns the report as JSON and the dashboard renders it.

## Main modules

- `backend/app/main.py`: application setup, routes, validation and response models.
- `backend/app/services/github_client.py`: asynchronous HTTP client for GitHub's public REST API.
- `backend/app/services/scoring.py`: deterministic, explainable scoring rules.
- `backend/app/services/database.py`: SQLite schema and analysis history operations.
- `backend/app/static/`: browser interface (HTML, CSS and vanilla JavaScript).

## Data model

The `analyses` table stores one row per successful analysis. Signals and recommendations are stored as JSON text and converted back to Python values when history is requested.

## Design decisions

- **No GitHub token is required:** only public profile data is requested. This keeps setup simple, but unauthenticated API rate limits apply.
- **No frontend framework:** vanilla JavaScript keeps the dashboard lightweight and makes the API interaction easy to inspect.
- **SQLite:** suitable for a single-instance MVP without an external database service.
- **Explainable score:** every point comes from a visible metadata rule. The score is not a judgement of programming skill.
- **Test isolation:** API tests replace the external GitHub client with deterministic test data, so the suite does not depend on network access or GitHub uptime.

## Current limitations

- Only the first 30 recently updated public repositories are included.
- The analyzer checks repository metadata, not source-code quality, README content, test coverage or security.
- SQLite is suitable for local/single-instance use. A multi-instance production deployment should use a managed database.
- Render's free filesystem is temporary; use persistent storage if analysis history must survive restarts and redeploys.

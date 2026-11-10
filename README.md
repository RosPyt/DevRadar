# DevRadar

![Tests](https://github.com/Spyrakoz1908/DevRadar/actions/workflows/tests.yml/badge.svg)

**An explainable GitHub portfolio analyzer built with Python and FastAPI.**

DevRadar analyzes public GitHub profile and repository metadata, turns it into practical recommendations, and keeps a local history of previous analyses.

> **Project status:** Functional MVP — version 1.0.0.

## Features

- Fetches public GitHub profile and repository data through the GitHub REST API.
- Calculates a transparent portfolio score using repository descriptions, licenses, and topics.
- Returns actionable recommendations based on missing metadata.
- Responsive dark dashboard served by FastAPI.
- Saves analysis history in SQLite.
- Interactive API documentation with Swagger UI.
- Automated tests and a GitHub Actions CI workflow for Python 3.10, 3.11, and 3.12.
- Docker configuration and a Render deployment blueprint.

The score is a lightweight portfolio presentation checklist. It is **not** a measure of developer skill, code quality, or employability.

## Tech stack

- Python 3.10+
- FastAPI and Pydantic
- HTTPX (async HTTP requests)
- SQLite (built-in Python database)
- HTML, CSS and vanilla JavaScript
- Pytest and GitHub Actions
- GitHub REST API

## Project structure

```text
DevRadar/
├── .github/workflows/tests.yml
├── docs/
│   └── architecture.md
├── backend/
│   └── app/
│       ├── static/
│       │   ├── app.js
│       │   ├── favicon.svg
│       │   ├── index.html
│       │   └── styles.css
│       ├── services/
│       │   ├── database.py
│       │   ├── github_client.py
│       │   └── scoring.py
│       └── main.py
├── tests/
│   ├── test_api.py
│   ├── test_database.py
│   └── test_scoring.py
├── .env.example
├── CONTRIBUTING.md
├── Dockerfile
├── render.yaml
├── requirements.txt
└── README.md
```

## Run locally

1. Clone the repository:

   ```bash
   git clone https://github.com/Spyrakoz1908/DevRadar.git
   cd DevRadar
   ```

2. Create and activate a virtual environment:

   **Windows PowerShell**
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the application from the repository root:

   ```bash
   uvicorn backend.app.main:app --reload
   ```

5. (Optional) Copy `.env.example` to `.env` and adjust the database path if needed. The default works without any environment file.

6. Open:
   - Dashboard: http://127.0.0.1:8000
   - API documentation: http://127.0.0.1:8000/docs
   - Health check: http://127.0.0.1:8000/health

The SQLite database is created automatically as `devradar.db` in the project root. To store it elsewhere, set `DEVRADAR_DATABASE_PATH`.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/health` | API health check |
| GET | `/api/analyze/{username}` | Analyze and save a public GitHub profile |
| GET | `/api/history?limit=10` | Return recent analyses (1–50) |

Example analysis:

```text
http://127.0.0.1:8000/api/analyze/torvalds
```

## Scoring model

| Signal | Weight |
|---|---:|
| Repositories with descriptions | 40% |
| Repositories with a license | 35% |
| Repositories with topics | 25% |

Each signal is calculated as the proportion of analyzed repositories that contain that metadata. The weights are intentionally visible and simple.

## Tests

Run the test suite:

```bash
python -m pytest -q
```

GitHub Actions runs the same test suite automatically on every push and pull request for Python 3.10, 3.11, and 3.12.

## Project documentation

- [Architecture and request flow](docs/architecture.md)
- [Contribution guide](CONTRIBUTING.md)

## Docker

Build and run:

```bash
docker build -t devradar .
docker run --rm -p 8000:8000 -e DEVRADAR_DATABASE_PATH=/tmp/devradar.db devradar
```

Then visit http://localhost:8000.

## Deployment

A Render Blueprint is included in `render.yaml`. You can import this repository in Render and deploy the web service. The free instance uses temporary local storage, so its SQLite history can be reset when the service restarts or redeploys. Use a persistent disk or managed database for durable production history.

## Limitations and privacy

- Only public GitHub profile and repository data is analyzed.
- Up to 30 recently updated public repositories are checked in the first version.
- GitHub API rate limits apply.
- Analysis history is stored locally by the running application; it is not shared between separate deployments.
- The score is a heuristic for repository presentation, not an objective ranking.

## License

No open-source license has been selected yet. Until a license is added, the source code is not automatically granted an open-source license.

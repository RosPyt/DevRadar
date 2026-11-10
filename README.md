# DevRadar

![Tests](https://github.com/Spyrakoz1908/DevRadar/actions/workflows/tests.yml/badge.svg)

**An explainable GitHub portfolio analyzer built with Python and FastAPI.**

DevRadar analyzes public GitHub profile metadata and turns it into practical, beginner-friendly recommendations. The goal is to help developers understand how to improve the presentation and discoverability of their projects.

> **Project status:** MVP in development — version 0.1.0.

## Current features

- Fetches public GitHub profile and repository data through the GitHub REST API.
- Calculates a transparent portfolio score using repository descriptions, licenses, and topics.
- Returns actionable recommendations.
- Exposes a small REST API with FastAPI.
- Includes unit tests for scoring and API endpoint tests.
- Runs the test suite automatically on pushes and pull requests with GitHub Actions (Python 3.10, 3.11 and 3.12).

The score is a lightweight portfolio hygiene indicator. It is **not** a measure of a developer's skill or code quality.

## Tech stack

- Python 3.10+
- FastAPI
- HTTPX
- Pydantic
- Pytest
- GitHub REST API

## Project structure

```text
DevRadar/
├── backend/
│   └── app/
│       ├── main.py
│       └── services/
│           ├── github_client.py
│           └── scoring.py
├── tests/
│   └── test_scoring.py
├── .gitignore
├── README.md
└── requirements.txt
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

4. Start the API from the repository root:

   ```bash
   uvicorn backend.app.main:app --reload
   ```

5. Open the interactive API documentation at http://127.0.0.1:8000/docs.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check API status |
| GET | `/api/analyze/{username}` | Analyze a public GitHub profile |

Example:

```text
http://127.0.0.1:8000/api/analyze/torvalds
```

## Run tests

From the repository root:

```bash
python -m pytest
```

## Current scoring model

| Signal | Weight |
|---|---:|
| Repositories with descriptions | 40% |
| Repositories with a license | 35% |
| Repositories with topics | 25% |

The weights are intentionally visible and simple. Future versions may add README quality, test coverage, maintenance signals, and more detailed repository analysis.

## Roadmap

- [x] Initial FastAPI backend
- [x] GitHub public profile integration
- [x] Explainable portfolio scoring
- [x] Unit tests for scoring
- [ ] Persistent analysis history with SQLite
- [ ] Repository-level README and test detection
- [ ] Dashboard frontend
- [x] CI workflow with GitHub Actions
- [ ] Deployment and API documentation

## Limitations

- Only public GitHub profile and repository data is analyzed.
- The first version checks up to 30 recently updated public repositories.
- GitHub API rate limits apply.
- The score is a heuristic and should be interpreted as guidance, not an objective ranking.

## License

No license has been selected yet. Until one is added, the repository's source code is not automatically granted an open-source license.

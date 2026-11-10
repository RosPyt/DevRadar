# Contributing

Thanks for taking an interest in DevRadar.

## Development setup

1. Fork and clone the repository.
2. Create a virtual environment.
3. Install dependencies with `python -m pip install -r requirements.txt`.
4. Run the tests with `python -m pytest -q`.
5. Start the app with `uvicorn backend.app.main:app --reload`.

## Before opening a pull request

- Add or update tests for behavior changes.
- Keep scoring rules explainable and document changes to their weights.
- Do not commit credentials, tokens, local databases or virtual environments.
- Keep user-facing error messages actionable.
- Update the README or architecture notes when behavior changes.

## Scope

DevRadar currently analyzes public GitHub metadata. Contributions that improve reliability, accessibility, documentation, tests or the usefulness of recommendations are welcome.

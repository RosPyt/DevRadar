"""Deterministic portfolio scoring rules used by DevRadar."""
from typing import Any


def calculate_portfolio_score(repositories: list[dict[str, Any]]) -> dict[str, Any]:
    """Score public repositories using simple, explainable quality signals."""
    if not repositories:
        return {
            "score": 0,
            "grade": "N/A",
            "signals": {"has_description": 0, "has_license": 0, "has_topics": 0},
            "recommendations": ["Publish a first project so your portfolio can be evaluated."],
        }

    total = len(repositories)
    described = sum(bool(repo.get("description")) for repo in repositories)
    licensed = sum(bool(repo.get("license")) for repo in repositories)
    with_topics = sum(bool(repo.get("topics")) for repo in repositories)

    # These are deliberately simple MVP signals, not a judgement of developer skill.
    score = round(
        100 * (
            0.40 * described / total
            + 0.35 * licensed / total
            + 0.25 * with_topics / total
        )
    )

    recommendations = []
    if described < total:
        recommendations.append("Add a clear description to repositories that are missing one.")
    if licensed < total:
        recommendations.append("Consider adding an appropriate LICENSE file to your open-source projects.")
    if with_topics < total:
        recommendations.append("Add relevant GitHub topics so people can discover your projects.")
    if not recommendations:
        recommendations.append("Great baseline! Next, improve project documentation and add automated tests.")

    grade = "Excellent" if score >= 85 else "Good" if score >= 65 else "Getting started"
    return {
        "score": score,
        "grade": grade,
        "signals": {
            "has_description": described,
            "has_license": licensed,
            "has_topics": with_topics,
        },
        "recommendations": recommendations,
    }

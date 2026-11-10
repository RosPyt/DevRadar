from backend.app.services.scoring import calculate_portfolio_score


def test_empty_portfolio_returns_zero_and_actionable_advice():
    result = calculate_portfolio_score([])
    assert result["score"] == 0
    assert result["grade"] == "N/A"
    assert result["recommendations"]


def test_complete_repositories_receive_full_score():
    repositories = [
        {"description": "A useful project", "license": {"key": "mit"}, "topics": ["python"]},
        {"description": "Another project", "license": {"key": "apache-2.0"}, "topics": ["api"]},
    ]
    result = calculate_portfolio_score(repositories)
    assert result["score"] == 100
    assert result["grade"] == "Excellent"


def test_missing_metadata_reduces_score():
    repositories = [
        {"description": None, "license": None, "topics": []},
        {"description": "A project", "license": {"key": "mit"}, "topics": ["python"]},
    ]
    result = calculate_portfolio_score(repositories)
    assert 0 < result["score"] < 100
    assert len(result["recommendations"]) == 3

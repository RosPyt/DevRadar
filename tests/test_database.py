from backend.app.services.database import initialize_database, list_analyses, save_analysis


def test_analysis_is_saved_and_returned_in_history(tmp_path, monkeypatch):
    database_file = tmp_path / "test.db"
    monkeypatch.setenv("DEVRADAR_DATABASE_PATH", str(database_file))
    initialize_database()
    analysis = {
        "username": "octocat",
        "name": "The Octocat",
        "avatar_url": "https://example.com/avatar.png",
        "profile_url": "https://github.com/octocat",
        "public_repositories": 5,
        "followers": 10,
        "score": 80,
        "grade": "Good",
        "signals": {"has_description": 4, "has_license": 3, "has_topics": 2},
        "recommendations": ["Add more topics."],
    }
    saved_id = save_analysis(analysis)
    history = list_analyses()
    assert saved_id == 1
    assert len(history) == 1
    assert history[0]["username"] == "octocat"
    assert history[0]["signals"]["has_topics"] == 2
    assert history[0]["recommendations"] == ["Add more topics."]
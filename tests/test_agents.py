from graphs.workflow import build_graph, run_validation


def test_graph_builds():
    assert build_graph() is not None


def test_run_validation_without_keys(monkeypatch):
    for key in [
        "ANTHROPIC_API_KEY",
        "PERPLEXITY_API_KEY",
        "CRUNCHBASE_API_KEY",
        "REDDIT_CLIENT_ID",
        "REDDIT_CLIENT_SECRET",
        "YOUTUBE_API_KEY",
    ]:
        monkeypatch.delenv(key, raising=False)

    result = run_validation("AI tool for accountants", "B2B SaaS")
    assert result["startup_idea"] == "AI tool for accountants"
    assert "pmf_score" in result
    assert result["errors"]

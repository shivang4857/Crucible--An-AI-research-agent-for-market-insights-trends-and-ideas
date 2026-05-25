import sys
import types

from tools.crunchbase_signal import get_funding_signals
from tools.perplexity_search import perplexity_search
from tools.reddit_signal import get_reddit_signals
from tools.youtube_signal import get_youtube_signals


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def raise_for_status(self):
        return None

    def json(self):
        return self.data


def test_perplexity_missing_key(monkeypatch):
    monkeypatch.delenv("PERPLEXITY_API_KEY", raising=False)
    monkeypatch.setattr("tools.perplexity_search.call_claude", lambda *args, **kwargs: "fallback brief")
    result = perplexity_search("market")
    assert "CLAUDE_FALLBACK_NOT_LIVE_VERIFIED" in result
    assert "fallback brief" in result


def test_perplexity_success(monkeypatch):
    monkeypatch.setenv("PERPLEXITY_API_KEY", "test")

    def fake_post(*args, **kwargs):
        return FakeResponse({"choices": [{"message": {"content": "answer"}}], "citations": ["source"]})

    monkeypatch.setattr("tools.perplexity_search.requests.post", fake_post)
    assert "answer" in perplexity_search("market")


def test_reddit_missing_key(monkeypatch):
    monkeypatch.delenv("REDDIT_CLIENT_ID", raising=False)
    monkeypatch.delenv("REDDIT_CLIENT_SECRET", raising=False)
    result = get_reddit_signals("topic")
    assert result["post_count"] == 0
    assert "error" in result


def test_reddit_success(monkeypatch):
    monkeypatch.setenv("REDDIT_CLIENT_ID", "id")
    monkeypatch.setenv("REDDIT_CLIENT_SECRET", "secret")

    class FakePost:
        id = "1"
        title = "I wish there was a cheaper tool for this problem"
        selftext = "Current tools are expensive and frustrating."
        score = 10

    class FakeSubreddit:
        def search(self, *args, **kwargs):
            return [FakePost()]

    class FakeReddit:
        def __init__(self, *args, **kwargs):
            pass

        def subreddit(self, name):
            return FakeSubreddit()

    fake_praw = types.SimpleNamespace(Reddit=FakeReddit)
    monkeypatch.setitem(sys.modules, "praw", fake_praw)
    result = get_reddit_signals("topic")
    assert result["post_count"] == 1
    assert result["demand_signals"]


def test_youtube_missing_key(monkeypatch):
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    result = get_youtube_signals("topic")
    assert result["video_count"] == 0
    assert "error" in result


def test_youtube_success(monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "key")

    class FakeRequest:
        def __init__(self, data):
            self.data = data

        def execute(self):
            return self.data

    class FakeSearch:
        def list(self, **kwargs):
            return FakeRequest({"items": [{"id": {"videoId": "v1"}, "snippet": {"title": "T"}}]})

    class FakeVideos:
        def list(self, **kwargs):
            return FakeRequest(
                {
                    "items": [
                        {
                            "statistics": {"viewCount": "200000", "likeCount": "5000", "commentCount": "500"},
                            "snippet": {"channelTitle": "Channel", "title": "Video"},
                        }
                    ]
                }
            )

    class FakeYouTube:
        def search(self):
            return FakeSearch()

        def videos(self):
            return FakeVideos()

    discovery = types.SimpleNamespace(build=lambda *args, **kwargs: FakeYouTube())
    googleapiclient = types.SimpleNamespace(discovery=discovery)
    monkeypatch.setitem(sys.modules, "googleapiclient", googleapiclient)
    monkeypatch.setitem(sys.modules, "googleapiclient.discovery", discovery)
    result = get_youtube_signals("topic")
    assert result["video_count"] == 1
    assert result["market_signal"] == "moderate"


def test_crunchbase_missing_key(monkeypatch):
    monkeypatch.delenv("CRUNCHBASE_API_KEY", raising=False)
    monkeypatch.setattr("tools.crunchbase_signal.call_claude", lambda *args, **kwargs: "fallback funding brief")
    result = get_funding_signals("topic")
    assert result["company_count"] == 0
    assert result["source"] == "claude_fallback_not_live_verified"
    assert result["fallback_research"] == "fallback funding brief"


def test_crunchbase_success(monkeypatch):
    monkeypatch.setenv("CRUNCHBASE_API_KEY", "key")

    def fake_post(*args, **kwargs):
        return FakeResponse(
            {
                "entities": [
                    {
                        "properties": {
                            "identifier": {"value": "Acme"},
                            "funding_total": 1000000,
                            "last_funding_at": "2026-01-01T00:00:00Z",
                            "last_funding_type": "seed",
                            "investor_identifiers": [{"value": "Fund A"}],
                        }
                    }
                ]
            }
        )

    monkeypatch.setattr("tools.crunchbase_signal.requests.post", fake_post)
    result = get_funding_signals("topic")
    assert result["company_count"] == 1
    assert result["total_invested"] == 1000000

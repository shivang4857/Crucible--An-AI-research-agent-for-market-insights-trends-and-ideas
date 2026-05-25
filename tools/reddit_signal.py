import os
from collections import Counter

from config import REDDIT_SUBREDDITS


def _empty_result(error: str | None = None) -> dict:
    result = {
        "top_complaints": [],
        "demand_signals": [],
        "competitor_mentions": [],
        "sentiment_score": {"positive": 0, "neutral": 0, "negative": 0},
        "post_count": 0,
        "top_post_titles": [],
    }
    if error:
        result["error"] = error
    return result


def _classify_sentiment(text: str) -> str:
    lower = text.lower()
    negative_words = ["hate", "broken", "expensive", "frustrating", "problem", "pain", "wish"]
    positive_words = ["love", "great", "useful", "recommend", "excellent", "solved"]
    if any(word in lower for word in negative_words):
        return "negative"
    if any(word in lower for word in positive_words):
        return "positive"
    return "neutral"


def get_reddit_signals(topic: str) -> dict:
    """
    Search Reddit for a topic across startup and business subreddits.
    Returns structured demand, complaint, competitor, and sentiment signals.
    """
    if not os.getenv("REDDIT_CLIENT_ID") or not os.getenv("REDDIT_CLIENT_SECRET"):
        return _empty_result("REDDIT_CLIENT_ID or REDDIT_CLIENT_SECRET is not set.")

    try:
        import praw
    except Exception as exc:
        return _empty_result(f"PRAW is unavailable: {exc}")

    try:
        reddit = praw.Reddit(
            client_id=os.getenv("REDDIT_CLIENT_ID"),
            client_secret=os.getenv("REDDIT_CLIENT_SECRET"),
            user_agent=os.getenv("REDDIT_USER_AGENT", "IdeaValidatorBot/1.0"),
        )
        posts = []
        for subreddit_name in REDDIT_SUBREDDITS:
            subreddit = reddit.subreddit(subreddit_name)
            posts.extend(subreddit.search(topic, limit=12, sort="relevance", time_filter="year"))

        unique_posts = {getattr(post, "id", f"{post.title}-{post.score}"): post for post in posts}
        ranked_posts = sorted(unique_posts.values(), key=lambda post: getattr(post, "score", 0), reverse=True)
        titles = [post.title for post in ranked_posts[:5]]

        complaint_terms = ["problem", "pain", "hate", "frustrating", "expensive", "manual", "broken"]
        demand_terms = ["wish", "looking for", "is there", "need a tool", "any tool", "alternative"]
        competitor_terms = ["use ", "using ", "tried ", "alternative to ", "replaced "]

        complaints = []
        demand = []
        competitors = []
        sentiments = Counter()
        for post in ranked_posts:
            text = f"{getattr(post, 'title', '')} {getattr(post, 'selftext', '')}"
            lower = text.lower()
            sentiments[_classify_sentiment(text)] += 1
            if any(term in lower for term in complaint_terms):
                complaints.append(getattr(post, "title", ""))
            if any(term in lower for term in demand_terms):
                demand.append(getattr(post, "title", ""))
            if any(term in lower for term in competitor_terms):
                competitors.append(getattr(post, "title", ""))

        return {
            "top_complaints": complaints[:5],
            "demand_signals": demand[:5],
            "competitor_mentions": competitors[:5],
            "sentiment_score": {
                "positive": sentiments["positive"],
                "neutral": sentiments["neutral"],
                "negative": sentiments["negative"],
            },
            "post_count": len(ranked_posts),
            "top_post_titles": titles,
        }
    except Exception as exc:
        return _empty_result(f"Reddit request failed: {exc}")

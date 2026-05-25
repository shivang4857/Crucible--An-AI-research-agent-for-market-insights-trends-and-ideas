import os


def _empty_result(error: str | None = None) -> dict:
    result = {
        "video_count": 0,
        "total_views": 0,
        "avg_engagement": 0.0,
        "top_channels": [],
        "trending": False,
        "sample_titles": [],
        "market_signal": "weak",
    }
    if error:
        result["error"] = error
    return result


def _market_signal(total_views: int) -> str:
    if total_views >= 1_000_000:
        return "strong"
    if total_views >= 100_000:
        return "moderate"
    return "weak"


def get_youtube_signals(topic: str) -> dict:
    """
    Search YouTube for videos about a business idea or problem space.
    Returns volume, engagement, channel, trend, and signal strength data.
    """
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        return _empty_result("YOUTUBE_API_KEY is not set.")

    try:
        from googleapiclient.discovery import build
    except Exception as exc:
        return _empty_result(f"google-api-python-client is unavailable: {exc}")

    try:
        youtube = build("youtube", "v3", developerKey=api_key)
        search_response = (
            youtube.search()
            .list(q=topic, part="snippet", type="video", maxResults=10, order="relevance")
            .execute()
        )
        items = search_response.get("items", [])
        video_ids = [item["id"]["videoId"] for item in items if item.get("id", {}).get("videoId")]
        if not video_ids:
            return _empty_result()

        stats_response = (
            youtube.videos()
            .list(part="statistics,snippet", id=",".join(video_ids))
            .execute()
        )
        videos = stats_response.get("items", [])
        total_views = 0
        likes = 0
        comments = 0
        channels = []
        titles = []
        for video in videos:
            stats = video.get("statistics", {})
            snippet = video.get("snippet", {})
            total_views += int(stats.get("viewCount", 0))
            likes += int(stats.get("likeCount", 0))
            comments += int(stats.get("commentCount", 0))
            if snippet.get("channelTitle"):
                channels.append(snippet["channelTitle"])
            if snippet.get("title"):
                titles.append(snippet["title"])

        avg_engagement = (likes + comments) / total_views if total_views else 0.0
        return {
            "video_count": len(videos),
            "total_views": total_views,
            "avg_engagement": avg_engagement,
            "top_channels": list(dict.fromkeys(channels))[:5],
            "trending": total_views >= 100_000 and avg_engagement >= 0.01,
            "sample_titles": titles[:5],
            "market_signal": _market_signal(total_views),
        }
    except Exception as exc:
        return _empty_result(f"YouTube request failed: {exc}")

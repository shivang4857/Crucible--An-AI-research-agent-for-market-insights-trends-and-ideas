import os

import requests

from config import PERPLEXITY_MODEL, PERPLEXITY_URL
from models.claude_client import call_claude


def _claude_search_fallback(query: str, reason: str) -> str:
    prompt = f"""
You are standing in for a missing live web search API.

Reason live search was unavailable: {reason}
Original research query: {query}

Produce the best possible research brief from general knowledge. Be explicit that
this is Claude-generated fallback research, not live web-verified data. Include:
- likely facts or patterns
- what needs live verification
- suggested search terms or sources to verify later

Do not invent citations, URLs, recent funding amounts, or current pricing.
"""
    fallback = call_claude(prompt, max_tokens=1200)
    return f"CLAUDE_FALLBACK_NOT_LIVE_VERIFIED\nReason: {reason}\n\n{fallback}"


def perplexity_search(query: str, max_tokens: int = 1500) -> str:
    """
    Send query to Perplexity Sonar Pro.
    Returns the text answer with citations.
    Handles errors gracefully and never raises.
    """
    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        return _claude_search_fallback(query, "PERPLEXITY_API_KEY is not set.")

    payload = {
        "model": PERPLEXITY_MODEL,
        "messages": [
            {
                "role": "system",
                "content": "Answer with concise market intelligence and include citations when available.",
            },
            {"role": "user", "content": query},
        ],
        "max_tokens": max_tokens,
        "temperature": 0.2,
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(PERPLEXITY_URL, json=payload, headers=headers, timeout=45)
        response.raise_for_status()
        data = response.json()
        content = data["choices"][0]["message"]["content"]
        citations = data.get("citations") or data.get("search_results") or []
        if citations:
            return f"{content}\n\nCitations:\n{citations}"
        return content
    except Exception as exc:
        return _claude_search_fallback(query, f"Perplexity request failed: {exc}")

import os
from datetime import UTC, datetime, timedelta

import requests

from config import CRUNCHBASE_SEARCH_URL
from models.claude_client import call_claude


def _empty_result(error: str | None = None) -> dict:
    result = {
        "recent_funding": [],
        "total_invested": 0,
        "investor_names": [],
        "company_count": 0,
        "avg_round_size": 0,
        "trend": "steady",
    }
    if error:
        result["error"] = error
    return result


def _claude_funding_fallback(topic: str, reason: str) -> dict:
    prompt = f"""
You are standing in for a missing structured startup funding database.

Reason Crunchbase was unavailable: {reason}
Topic: {topic}

Produce a cautious funding-signal brief from general knowledge. Be explicit that
this is Claude-generated fallback research, not Crunchbase/live-verified data.
Include:
- likely funded company categories in this space
- investor archetypes likely to care
- whether funding interest is plausibly hot, warm, cold, or unknown
- what exact facts need verification from Crunchbase, PitchBook, SEC EDGAR, company press releases, or investor portfolio pages

Do not invent precise recent round amounts, exact dates, or investor names unless they are broadly known.
"""
    fallback = call_claude(prompt, max_tokens=1200)
    return {
        "recent_funding": [],
        "total_invested": 0,
        "investor_names": [],
        "company_count": 0,
        "avg_round_size": 0,
        "trend": "unknown",
        "source": "claude_fallback_not_live_verified",
        "fallback_reason": reason,
        "fallback_research": fallback,
    }


def _extract_money(properties: dict) -> int:
    for key in ("funding_total", "money_raised", "last_funding_total", "total_funding_usd"):
        value = properties.get(key)
        if isinstance(value, (int, float)):
            return int(value)
        if isinstance(value, dict) and isinstance(value.get("value_usd"), (int, float)):
            return int(value["value_usd"])
    return 0


def get_funding_signals(topic: str) -> dict:
    """
    Search Crunchbase for companies in a space and summarize funding signals.
    Handles missing keys and API failures without raising.
    """
    api_key = os.getenv("CRUNCHBASE_API_KEY")
    if not api_key:
        return _claude_funding_fallback(topic, "CRUNCHBASE_API_KEY is not set.")

    payload = {
        "field_ids": [
            "identifier",
            "short_description",
            "funding_total",
            "last_funding_at",
            "last_funding_type",
            "investor_identifiers",
        ],
        "query": [
            {
                "type": "predicate",
                "field_id": "short_description",
                "operator_id": "contains",
                "values": [topic],
            }
        ],
        "limit": 25,
    }
    headers = {"X-cb-user-key": api_key, "Content-Type": "application/json"}

    try:
        response = requests.post(CRUNCHBASE_SEARCH_URL, json=payload, headers=headers, timeout=45)
        response.raise_for_status()
        data = response.json()
        entities = data.get("entities", [])
        recent_cutoff = datetime.now(UTC).date() - timedelta(days=730)
        recent_funding = []
        total_invested = 0
        investors = []

        for entity in entities:
            properties = entity.get("properties", {})
            identifier = properties.get("identifier", {})
            company_name = identifier.get("value") if isinstance(identifier, dict) else str(identifier)
            money = _extract_money(properties)
            total_invested += money
            last_funding_at = properties.get("last_funding_at")
            if last_funding_at:
                try:
                    funding_date = datetime.fromisoformat(last_funding_at.replace("Z", "+00:00")).date()
                    if funding_date >= recent_cutoff:
                        recent_funding.append(
                            {
                                "company": company_name,
                                "date": last_funding_at,
                                "round": properties.get("last_funding_type"),
                                "amount": money,
                            }
                        )
                except ValueError:
                    pass

            for investor in properties.get("investor_identifiers") or []:
                if isinstance(investor, dict) and investor.get("value"):
                    investors.append(investor["value"])

        company_count = len(entities)
        avg_round_size = int(total_invested / company_count) if company_count else 0
        if len(recent_funding) >= 5:
            trend = "heating up"
        elif len(recent_funding) <= 1:
            trend = "cooling"
        else:
            trend = "steady"

        return {
            "recent_funding": recent_funding[:10],
            "total_invested": total_invested,
            "investor_names": list(dict.fromkeys(investors))[:10],
            "company_count": company_count,
            "avg_round_size": avg_round_size,
            "trend": trend,
        }
    except Exception as exc:
        return _claude_funding_fallback(topic, f"Crunchbase request failed: {exc}")

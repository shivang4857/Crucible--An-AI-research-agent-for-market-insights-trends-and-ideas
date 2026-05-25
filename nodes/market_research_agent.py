from models.claude_client import call_claude
from nodes.utils import collect_error_strings, state_value
from state.agent_state import AgentState
from tools.perplexity_search import perplexity_search


def market_research_agent(state: AgentState) -> dict:
    idea = state_value(state, "startup_idea")
    industry = state_value(state, "industry")

    market_size = perplexity_search(
        f"What is the total addressable market size for {idea}? Include TAM SAM SOM estimates, "
        "growth rate, CAGR, and key industry reports. Include the year of data."
    )
    trends = perplexity_search(
        f"What are the top 5 emerging trends in {industry} in 2025-2026? What conferences or "
        "events are happening in this space? What do analysts predict for this market in next 3 years?"
    )
    timing = perplexity_search(
        f"Is now a good time to enter the {industry} market? What recent regulatory changes, "
        "technology shifts, or macro events make this space more or less attractive right now?"
    )

    prompt = f"""
You are a senior market analyst. Given the following market research data, produce a structured analysis.

Market Size Data: {market_size}
Industry Trends: {trends}
Timing Analysis: {timing}

Produce output in this exact format:

TAM: $X billion
SAM: $X billion
SOM (Year 1 realistic): $X million
Growth Rate: X% CAGR
Market Timing: Early / Right on time / Late / Too early
Timing Rationale: [2 sentences]

Top 3 Trends:
1. [trend + why it matters for this idea]
2. [trend + why it matters for this idea]
3. [trend + why it matters for this idea]

Key Risk from Market: [biggest market-level risk]
Market Score: X/10
"""
    output = call_claude(prompt)
    errors = collect_error_strings(market_size, trends, timing, output)
    return {"market_research": output, "errors": [f"market_research_agent: {err}" for err in errors]}

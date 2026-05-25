from models.claude_client import call_claude
from nodes.utils import collect_error_strings, format_data, state_value, topic_from_state
from state.agent_state import AgentState
from tools.crunchbase_signal import get_funding_signals
from tools.perplexity_search import perplexity_search


def financial_signal_agent(state: AgentState) -> dict:
    topic = topic_from_state(state)
    industry = state_value(state, "industry")

    crunchbase_result = get_funding_signals(topic)
    funding_news = perplexity_search(
        f"Which companies in {industry} recently raised funding in 2024-2025? What were the "
        "round sizes, lead investors, and what does this signal about the market? Are any "
        "companies in this space profitable?"
    )

    prompt = f"""
You are a venture capital analyst. Given this funding data,
assess the financial attractiveness of entering this market.

Crunchbase Data: {format_data(crunchbase_result)}
Recent Funding News: {funding_news}

Produce output in this exact format:

Total Funding in Space (last 2 years): $X
Number of Companies Funded: X
Average Round Size: $X
Notable Investors Active Here: [list top 3]
Biggest Recent Round: [company - $amount - date]

Investor Sentiment: Hot / Warm / Cold / Unknown
Rationale: [2 sentences on why]

Profitability Signal: [are companies in this space making money?]
Financial Risk: [biggest financial risk for a new entrant]
Financial Score: X/10
"""
    output = call_claude(prompt)
    errors = collect_error_strings(crunchbase_result, funding_news, output)
    return {"financial_signals": output, "errors": [f"financial_signal_agent: {err}" for err in errors]}

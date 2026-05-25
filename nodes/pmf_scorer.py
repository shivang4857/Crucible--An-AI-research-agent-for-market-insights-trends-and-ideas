from models.claude_client import call_claude
from nodes.utils import build_full_report, collect_error_strings, parse_conditions, parse_score, parse_verdict, state_value
from state.agent_state import AgentState


def pmf_scorer(state: AgentState) -> dict:
    prompt = f"""
You are the final decision engine for startup idea validation.
You have received comprehensive research from 8 specialized agents.
Score this idea objectively. Be honest - a bad score saves the founder months of wasted time and money.

FULL RESEARCH:
Market Research: {state_value(state, "market_research")}
Financial Signals: {state_value(state, "financial_signals")}
Social Signals: {state_value(state, "social_signals")}
Competitor Landscape: {state_value(state, "competitor_list")}
Competitor Moats: {state_value(state, "moat_analysis")}
Moat Destruction Strategy: {state_value(state, "moat_destruction")}
Moats We Can Build: {state_value(state, "moat_builder")}
Investor Narrative: {state_value(state, "investor_narrative")}

Score each dimension from 0-10:

PROBLEM CLARITY: X/10
[Is the problem real and well-defined?]

MARKET SIZE: X/10
[Is the market large enough to build a $10M+ business?]

TIMING: X/10
[Is now the right time to enter?]

COMPETITION GAP: X/10
[Is there a real gap, or is the market too crowded?]

SOCIAL DEMAND: X/10
[Are real people expressing this pain online?]

MOAT POTENTIAL: X/10
[Can a defensible business be built here?]

FINANCIAL ATTRACTIVENESS: X/10
[Is the funding landscape and revenue model solid?]

INVESTOR READINESS: X/10
[Would this narrative excite a seed investor?]

FINAL PMF SCORE: [weighted average x 10 = X/100]

Weighting:
  Problem (15%) + Market (15%) + Timing (10%) +
  Competition (15%) + Social (20%) + Moat (10%) +
  Financial (10%) + Investor (5%)

VERDICT: GO / CONDITIONAL GO / NO-GO

If CONDITIONAL GO - list exact conditions:
1. [specific thing that must be validated first]
2. [specific thing that must be validated first]
3. [specific thing that must be validated first]

If NO-GO - explain what would need to change to make it a GO.

FIRST 3 ACTIONS IF YOU PROCEED:
1. [most important thing to do in next 7 days]
2. [most important thing to do in next 30 days]
3. [most important thing to do in next 90 days]

HONEST ONE-PARAGRAPH SUMMARY:
[Write this as if you are a brutally honest mentor who wants the founder to succeed. No fluff. Real talk.]
"""
    output = call_claude(prompt, max_tokens=2200)
    score = parse_score(output)
    verdict = parse_verdict(output)
    conditions = parse_conditions(output)
    errors = collect_error_strings(output)
    return {
        "pmf_score": score,
        "verdict": verdict,
        "conditions": conditions,
        "full_report": build_full_report(state, output),
        "errors": [f"pmf_scorer: {err}" for err in errors],
    }

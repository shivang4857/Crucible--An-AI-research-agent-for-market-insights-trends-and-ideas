from models.claude_client import call_claude
from nodes.utils import collect_error_strings, state_value
from state.agent_state import AgentState
from tools.perplexity_search import perplexity_search


def moat_destruction_agent(state: AgentState) -> dict:
    idea = state_value(state, "startup_idea")
    moat_analysis = state_value(state, "moat_analysis")
    competitor_list = state_value(state, "competitor_list")

    complaints = perplexity_search(
        f"What are the biggest complaints users have about competitors in this market in 2025? "
        f"Search G2, Reddit, Twitter, Hacker News for recent criticism. Idea: {idea}. "
        f"Known competitors: {competitor_list}. What feature requests go unanswered?"
    )
    recent_weaknesses = perplexity_search(
        f"Have competitors for {idea} raised prices recently? Have they dropped support for any "
        "features? Are there any recent controversies, layoffs, or product pivots?"
    )
    underserved = perplexity_search(
        f"What market segments do competitors for {idea} NOT serve well? Who is underserved? "
        "What use cases do they explicitly not support?"
    )

    prompt = f"""
You are a startup strategist with the mentality of a market attacker. Your job is to find the EXACT way to destroy each competitor's moat.

Competitor Moats (from previous agent): {moat_analysis}
Fresh Competitor Vulnerabilities: {complaints}
Recent Competitor Weaknesses: {recent_weaknesses}
Underserved Segments: {underserved}
Our Idea: {idea}

For EACH competitor, produce a destruction playbook:

COMPETITOR: [Name]
MOAT TO DESTROY: [their moat type]
---------------------------------
ATTACK VECTOR 1 - Price:
  Their price: [X]
  Your price to undercut: [Y]
  Who this wins over: [segment]

ATTACK VECTOR 2 - Signal Gap:
  What data/signal they DON'T have: [specific gap]
  How you fill it: [specific approach]
  Why this matters to users: [1 sentence]

ATTACK VECTOR 3 - Segment Attack:
  Who they underserve: [specific segment]
  How you own that segment: [specific approach]
  GTM motion to reach them: [specific channel]

ATTACK VECTOR 4 - Feature Gap:
  Top unanswered user request: [from complaints data]
  How you build it: [1 sentence]
  Time to build: [estimate]

WINNING MOVE: [single most powerful attack - 2 sentences]
ATTACK DIFFICULTY: Easy / Medium / Hard
TIME TO EXECUTE: [weeks/months]

After all competitors:
OVERALL DESTRUCTION STRATEGY:
Lead with: [which attack vector is most powerful overall]
First competitor to target: [who is most vulnerable right now]
GTM entry wedge: [specific segment + message to start with]
"""
    output = call_claude(prompt)
    errors = collect_error_strings(complaints, recent_weaknesses, underserved, output)
    return {"moat_destruction": output, "errors": [f"moat_destruction_agent: {err}" for err in errors]}

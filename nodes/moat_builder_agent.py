from models.claude_client import call_claude
from nodes.utils import collect_error_strings, state_value
from state.agent_state import AgentState
from tools.perplexity_search import perplexity_search


def moat_builder_agent(state: AgentState) -> dict:
    idea = state_value(state, "startup_idea")
    industry = state_value(state, "industry")
    destruction = state_value(state, "moat_destruction")

    defensible_moats = perplexity_search(
        f"What types of competitive moats are most defensible in {industry} SaaS companies in 2025? "
        f"What moats have helped companies in {industry} raise Series A funding?"
    )
    network_effects = perplexity_search(
        f"What data network effects exist in {industry}? How have successful companies in {industry} "
        "built switching costs that keep customers locked in?"
    )
    investor_preferences = perplexity_search(
        f"What are investors looking for in {industry} startups in 2025? What defensibility narratives "
        "are working in fundraising in this space right now?"
    )

    prompt = f"""
You are a startup architect designing a defensible business.
Based on the competitive landscape, the gaps in the market, and what moats work in this industry, design the exact moats this startup should build.

Competitor Moats We're Attacking: {destruction}
Industry Moat Research: {defensible_moats}
Network Effects Research: {network_effects}
Investor Moat Preferences: {investor_preferences}
Our Idea: {idea}

Design our moat stack in priority order:

MOAT 1 (Build First):
Name: [descriptive name]
Type: [Data/Network/Brand/Switching Cost/Tech/Distribution]
What it is: [2 sentences describing the moat]
How to build it: [3 specific steps]
Time to establish: [weeks/months]
Defensibility rating: X/10
Investor attractiveness: X/10
How hard to copy: [Easy/Medium/Hard/Very Hard]
Which competitor does this destroy: [name]

MOAT 2 (Build Second):
[same format]

MOAT 3 (Build Third):
[same format]

MOAT ROADMAP:
Month 1-3: [what moat foundation to lay]
Month 4-6: [what to compound]
Month 7-12: [what becomes defensible]
Year 2+: [what becomes very hard to replicate]

UNFAIR ADVANTAGE:
What do we have that nobody else can easily get?
[Be specific - founder background, data access, distribution, technology, timing]

INVESTOR SOUNDBITE ON MOAT:
[1 sentence that would make a VC lean forward]
"""
    output = call_claude(prompt)
    errors = collect_error_strings(defensible_moats, network_effects, investor_preferences, output)
    return {"moat_builder": output, "errors": [f"moat_builder_agent: {err}" for err in errors]}

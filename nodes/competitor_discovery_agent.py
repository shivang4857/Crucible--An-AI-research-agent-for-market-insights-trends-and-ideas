from models.claude_client import call_claude
from nodes.utils import collect_error_strings, state_value
from state.agent_state import AgentState
from tools.perplexity_search import perplexity_search


def competitor_discovery_agent(state: AgentState) -> dict:
    idea = state_value(state, "startup_idea")

    direct = perplexity_search(
        f"Who are the direct competitors to {idea}? List every company or tool that does exactly "
        "or nearly exactly what this idea proposes to do. Include pricing, founding year, user "
        "count if known, and funding status."
    )
    indirect = perplexity_search(
        f"What tools or solutions do people currently use as a workaround for the problem that "
        f"{idea} solves, even if those tools were not built specifically for this? Include Excel, "
        "manual processes, consulting firms if relevant."
    )
    adjacent = perplexity_search(
        f"Which large companies could easily add {idea}'s functionality to their existing product? "
        "Which ones have already started moving in this direction?"
    )
    graveyard = perplexity_search(
        f"Have any startups tried to build {idea} before and failed? What happened to them? "
        "Why did they fail? Search for shut down companies in this space."
    )

    prompt = f"""
You are a competitive intelligence analyst. Map the full competitive landscape for this idea.

Direct Competitors Data: {direct}
Indirect Competitors Data: {indirect}
Adjacent Threats Data: {adjacent}
Failed Attempts Data: {graveyard}

Produce output in this exact format:

DIRECT COMPETITORS:
[For each - Name | Pricing | Users | Funding | Key Feature]

INDIRECT COMPETITORS (current workarounds):
[list with why people use them]

ADJACENT THREATS (who could build this):
[list with threat level: Low/Medium/High]

GRAVEYARD (who tried and failed):
[list with reason for failure]

MARKET STRUCTURE:
Is this a winner-take-all market? [Yes/No/Partially]
How crowded is this space? [Empty/Light/Moderate/Crowded/Saturated]
Is there a clear market leader? [Yes - name them / No]

Competition Score: X/10 [10 = very easy competitive landscape]
Key Competitive Insight: [1 most important thing found]
"""
    output = call_claude(prompt)
    errors = collect_error_strings(direct, indirect, adjacent, graveyard, output)
    return {"competitor_list": output, "errors": [f"competitor_discovery_agent: {err}" for err in errors]}

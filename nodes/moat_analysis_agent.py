from models.claude_client import call_claude
from nodes.utils import collect_error_strings, extract_competitor_names, state_value
from state.agent_state import AgentState
from tools.perplexity_search import perplexity_search


def moat_analysis_agent(state: AgentState) -> dict:
    competitor_list = state_value(state, "competitor_list", "")
    competitors = extract_competitor_names(competitor_list)
    if not competitors:
        competitors = ["the top direct competitors in this market"]

    research_results = []
    for competitor in competitors[:5]:
        research_results.append(
            f"## {competitor}\n"
            + perplexity_search(
                f"What is {competitor}'s competitive moat? What makes them hard to compete against? "
                "What do their 1-star reviews on G2, Capterra, Trustpilot say? What do users "
                "complain about most? Have they raised prices recently or had any controversy?"
            )
        )

    prompt = f"""
You are a strategy consultant specializing in competitive moat analysis. Analyse each competitor's moat deeply.

Competitor Research: {"\n\n".join(research_results)}
Original Competitor List: {competitor_list}

For EACH competitor, produce this exact analysis:

COMPETITOR: [Name]
-----------------
Moat Type: [choose: Data Moat / Network Effect / Brand / Switching Cost / Price / Tech / Distribution / Regulatory / Talent]
Moat Strength: X/10
Moat Age: [how long they've had this advantage]
What Makes Them Hard To Beat: [2 sentences]
Their Real Hidden Weakness: [1 sentence - what they ignore]
1-Star Review Themes: [top 2-3 user complaints]
Recent Vulnerabilities: [any pricing change, controversy, gap]

Then at the end:
OVERALL MOAT LANDSCAPE:
Strongest Competitor: [name + why]
Most Vulnerable Competitor: [name + why]
Biggest Gap In The Market: [what no one is doing well]
"""
    output = call_claude(prompt)
    errors = collect_error_strings(*research_results, output)
    return {"moat_analysis": output, "errors": [f"moat_analysis_agent: {err}" for err in errors]}

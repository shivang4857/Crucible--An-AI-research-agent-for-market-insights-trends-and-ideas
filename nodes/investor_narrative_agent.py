from models.claude_client import call_claude
from nodes.utils import collect_error_strings, state_value
from state.agent_state import AgentState
from tools.perplexity_search import perplexity_search


def investor_narrative_agent(state: AgentState) -> dict:
    industry = state_value(state, "industry")

    fundraising_themes = perplexity_search(
        f"What startup narratives and pitches are getting funded in {industry} in 2025? "
        f"What themes are seed investors excited about? What language are successful {industry} "
        "founders using in their pitch decks?"
    )
    investor_objections = perplexity_search(
        f"What are the most common reasons investors pass on {industry} startups? What objections "
        f"do VCs raise when evaluating {industry} companies? What questions do investors ask most?"
    )
    target_investors = perplexity_search(
        f"Who are the top 10 venture capital firms and angel investors actively investing in {industry} "
        "in 2025? What portfolio companies do they already have? What check sizes do they write?"
    )

    prompt = f"""
You are a world-class pitch coach who has helped 200+ founders raise from top-tier VCs. Write the complete investor narrative for this startup based on all the research gathered.

All Research Gathered:
- Market: {state_value(state, "market_research")}
- Financials: {state_value(state, "financial_signals")}
- Social Signals: {state_value(state, "social_signals")}
- Competitors: {state_value(state, "competitor_list")}
- Competitor Moats: {state_value(state, "moat_analysis")}
- Destruction Strategy: {state_value(state, "moat_destruction")}
- Our Moats: {state_value(state, "moat_builder")}
- What's Working in Fundraising Now: {fundraising_themes}
- Investor Objections to Prepare For: {investor_objections}
- Target Investors: {target_investors}

Produce this complete investor package:

ONE-LINER:
[Single sentence. Problem + solution + scale. Max 20 words.]

ELEVATOR PITCH (30 seconds):
[3-4 sentences. Hook -> problem -> solution -> traction/insight]

THE NARRATIVE SLIDES (what each slide should say):

Slide 1 - Problem:
[The pain. Use real data from social signals and market research]

Slide 2 - Why Now:
[3 specific things happening in 2025 that make this the right moment]

Slide 3 - Solution:
[What you do differently. Lead with the moat, not the feature]

Slide 4 - Market Size:
[TAM/SAM/SOM with sources]

Slide 5 - Competition:
[Honest competitive map - why you win]

Slide 6 - Moat / Defensibility:
[Your moat stack - why this gets harder to copy over time]

Slide 7 - Business Model:
[Pricing, who pays, why they'll pay]

Slide 8 - Go-To-Market:
[First 100 customers - exactly how]

INVESTOR OBJECTIONS & YOUR ANSWERS:

Objection 1: [most likely objection]
Your answer: [sharp 2-sentence response]

Objection 2: [second most likely]
Your answer: [sharp 2-sentence response]

Objection 3: [third most likely]
Your answer: [sharp 2-sentence response]

TARGET INVESTORS:
[Top 5 specific VCs/angels to approach first - with reason why]

RED FLAGS TO FIX BEFORE PITCHING:
[Honest list of 2-3 things that will kill the pitch if unaddressed]
"""
    output = call_claude(prompt)
    errors = collect_error_strings(fundraising_themes, investor_objections, target_investors, output)
    return {"investor_narrative": output, "errors": [f"investor_narrative_agent: {err}" for err in errors]}

from models.claude_client import call_claude
from nodes.utils import collect_error_strings, format_data, state_value, topic_from_state
from state.agent_state import AgentState
from tools.perplexity_search import perplexity_search
from tools.reddit_signal import get_reddit_signals
from tools.youtube_signal import get_youtube_signals


def social_signal_agent(state: AgentState) -> dict:
    topic = topic_from_state(state)
    idea = state_value(state, "startup_idea")

    reddit_data = get_reddit_signals(topic)
    youtube_data = get_youtube_signals(topic)
    social_overview = perplexity_search(
        f"What are people saying about {idea} on social media, forums, and communities in 2025? "
        "What are the most common complaints people have about existing solutions? What influencers "
        "or creators are covering this space and what engagement are they getting?"
    )

    prompt = f"""
You are a social intelligence analyst specializing in finding product-market fit signals from online communities.

Reddit Signals: {format_data(reddit_data)}
YouTube Signals: {format_data(youtube_data)}
Social Media Overview: {social_overview}

Produce output in this exact format:

REDDIT SIGNALS:
Pain Points People Express: [top 3 complaints]
Demand Signals Found: [top 3 "I wish there was..." type posts]
Existing Tools They Mention: [what they currently use]
Community Size on Topic: [small/medium/large]

YOUTUBE SIGNALS:
Content Volume: [X videos found]
Total Views on Topic: [X views]
Engagement Level: [strong/moderate/weak]
Top Creators in Space: [list]
Trend Direction: [growing/stable/declining]

INFLUENCER SIGNAL:
Who is promoting solutions in this space: [names/channels]
Estimated Retention Signal: [based on engagement data]

OVERALL SOCIAL VERDICT:
Is there genuine pain being expressed online? [Yes/No/Partially]
Is there organic demand signal? [Yes/No/Partially]
Social Score: X/10
Key Insight: [1 sentence - the most important thing found]
"""
    output = call_claude(prompt)
    errors = collect_error_strings(reddit_data, youtube_data, social_overview, output)
    return {"social_signals": output, "errors": [f"social_signal_agent: {err}" for err in errors]}

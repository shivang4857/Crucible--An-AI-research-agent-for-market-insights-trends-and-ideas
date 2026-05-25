import re
from typing import AsyncIterator

from langgraph.graph import END, START, StateGraph

from nodes.competitor_discovery_agent import competitor_discovery_agent
from nodes.financial_signal_agent import financial_signal_agent
from nodes.investor_narrative_agent import investor_narrative_agent
from nodes.market_research_agent import market_research_agent
from nodes.moat_analysis_agent import moat_analysis_agent
from nodes.moat_builder_agent import moat_builder_agent
from nodes.moat_destruction_agent import moat_destruction_agent
from nodes.pmf_scorer import pmf_scorer
from nodes.social_signal_agent import social_signal_agent
from state.agent_state import AgentState


AGENT_SEQUENCE = [
    "market_research_agent",
    "financial_signal_agent",
    "social_signal_agent",
    "competitor_discovery_agent",
    "moat_analysis_agent",
    "moat_destruction_agent",
    "moat_builder_agent",
    "investor_narrative_agent",
    "pmf_scorer",
]


def _extract_industry(idea: str) -> str:
    lowered = idea.lower()
    industry_patterns = [
        (r"\b(ai|machine learning|ml)\b", "AI software"),
        (r"\b(fintech|payments|banking|lending|finance)\b", "fintech"),
        (r"\b(healthcare|health|clinic|patient|medical)\b", "healthcare"),
        (r"\b(education|edtech|school|learning|student)\b", "education technology"),
        (r"\b(real estate|property|mortgage)\b", "real estate technology"),
        (r"\b(retail|ecommerce|commerce|shop|store)\b", "commerce"),
        (r"\b(climate|energy|carbon|sustainability)\b", "climate technology"),
        (r"\b(hr|hiring|recruiting|talent)\b", "HR technology"),
        (r"\b(marketing|sales|crm|lead)\b", "sales and marketing software"),
    ]
    for pattern, industry in industry_patterns:
        if re.search(pattern, lowered):
            return industry
    return "software"


def _extract_target_market(idea: str) -> str:
    match = re.search(r"\bfor\s+([^.,;]+)", idea, flags=re.IGNORECASE)
    if match:
        return match.group(1).strip()
    return "early adopters with the stated problem"


def _initial_state(idea: str, business_model: str = "B2B SaaS") -> AgentState:
    return {
        "startup_idea": idea,
        "industry": _extract_industry(idea),
        "business_model": business_model,
        "target_market": _extract_target_market(idea),
        "market_research": "",
        "financial_signals": "",
        "social_signals": "",
        "competitor_list": "",
        "moat_analysis": "",
        "moat_destruction": "",
        "moat_builder": "",
        "investor_narrative": "",
        "pmf_score": 0,
        "verdict": "",
        "conditions": [],
        "full_report": "",
        "errors": [],
    }


def build_graph():
    graph_builder = StateGraph(AgentState)

    graph_builder.add_node("market_research_agent", market_research_agent)
    graph_builder.add_node("financial_signal_agent", financial_signal_agent)
    graph_builder.add_node("social_signal_agent", social_signal_agent)
    graph_builder.add_node("competitor_discovery_agent", competitor_discovery_agent)
    graph_builder.add_node("moat_analysis_agent", moat_analysis_agent)
    graph_builder.add_node("moat_destruction_agent", moat_destruction_agent)
    graph_builder.add_node("moat_builder_agent", moat_builder_agent)
    graph_builder.add_node("investor_narrative_agent", investor_narrative_agent)
    graph_builder.add_node("pmf_scorer", pmf_scorer)

    graph_builder.add_edge(START, "market_research_agent")
    graph_builder.add_edge(START, "financial_signal_agent")
    graph_builder.add_edge(START, "social_signal_agent")
    graph_builder.add_edge(START, "competitor_discovery_agent")
    graph_builder.add_edge(
        [
            "market_research_agent",
            "financial_signal_agent",
            "social_signal_agent",
            "competitor_discovery_agent",
        ],
        "moat_analysis_agent",
    )
    graph_builder.add_edge("moat_analysis_agent", "moat_destruction_agent")
    graph_builder.add_edge("moat_destruction_agent", "moat_builder_agent")
    graph_builder.add_edge("moat_builder_agent", "investor_narrative_agent")
    graph_builder.add_edge("investor_narrative_agent", "pmf_scorer")
    graph_builder.add_edge("pmf_scorer", END)

    return graph_builder.compile()


graph = build_graph()


def run_validation(idea: str, business_model: str = "B2B SaaS") -> AgentState:
    return graph.invoke(_initial_state(idea, business_model))


async def stream_validation(idea: str, business_model: str = "B2B SaaS") -> AsyncIterator[dict]:
    async for event in graph.astream(_initial_state(idea, business_model), stream_mode="updates"):
        yield event

import operator
from typing import Annotated, TypedDict


class AgentState(TypedDict, total=False):
    # Input
    startup_idea: str
    industry: str
    business_model: str
    target_market: str

    # Agent outputs
    market_research: str
    financial_signals: str
    social_signals: str
    competitor_list: str
    moat_analysis: str
    moat_destruction: str
    moat_builder: str
    investor_narrative: str

    # Final
    pmf_score: int
    verdict: str
    conditions: list[str]
    full_report: str

    # Metadata
    errors: Annotated[list[str], operator.add]

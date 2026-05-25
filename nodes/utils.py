import json
import re
from typing import Any

from state.agent_state import AgentState


def state_value(state: AgentState, key: str, default: str = "Unknown") -> str:
    value = state.get(key)
    if value is None or value == "":
        return default
    return str(value)


def topic_from_state(state: AgentState) -> str:
    idea = state_value(state, "startup_idea", "")
    industry = state_value(state, "industry", "")
    return f"{idea} ({industry})".strip()


def format_data(data: Any) -> str:
    if isinstance(data, str):
        return data
    return json.dumps(data, indent=2, sort_keys=True, default=str)


def error_update(agent_name: str, output_key: str, message: str) -> dict:
    return {
        output_key: f"{agent_name} could not complete live research.\n\n{message}",
        "errors": [f"{agent_name}: {message}"],
    }


def collect_error_strings(*values: Any) -> list[str]:
    errors = []
    for value in values:
        if isinstance(value, str) and value.startswith("ERROR:"):
            errors.append(value)
        elif isinstance(value, dict) and value.get("error"):
            errors.append(str(value["error"]))
    return errors


def extract_competitor_names(competitor_list: str, limit: int = 5) -> list[str]:
    names = []
    for line in competitor_list.splitlines():
        stripped = line.strip(" -*\t")
        if not stripped or stripped.lower().startswith(("direct competitors", "indirect", "adjacent", "graveyard")):
            continue
        match = re.match(r"(?:\d+\.\s*)?([A-Z][A-Za-z0-9 .&+-]{1,48})(?:\s*[|:-]|$)", stripped)
        if match:
            candidate = match.group(1).strip()
            if 1 < len(candidate.split()) <= 5 and candidate not in names:
                names.append(candidate)
        if len(names) >= limit:
            break
    return names


def parse_score(text: str) -> int:
    patterns = [
        r"FINAL PMF SCORE:\s*(\d{1,3})\s*/\s*100",
        r"PMF SCORE:\s*(\d{1,3})\s*/\s*100",
        r"(\d{1,3})\s*/\s*100",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return max(0, min(100, int(match.group(1))))
    return 0


def parse_verdict(text: str) -> str:
    match = re.search(r"VERDICT:\s*(GO|CONDITIONAL GO|NO-GO)", text, flags=re.IGNORECASE)
    if match:
        return match.group(1).upper()
    return "CONDITIONAL GO"


def parse_conditions(text: str) -> list[str]:
    section_match = re.search(
        r"If CONDITIONAL GO.*?(?:\n|:)(.*?)(?:If NO-GO|FIRST 3 ACTIONS|HONEST ONE-PARAGRAPH SUMMARY|$)",
        text,
        flags=re.IGNORECASE | re.DOTALL,
    )
    section = section_match.group(1) if section_match else ""
    conditions = []
    for line in section.splitlines():
        stripped = re.sub(r"^\s*(?:\d+\.|-)\s*", "", line).strip()
        if stripped:
            conditions.append(stripped)
    return conditions[:5]


def build_full_report(state: AgentState, final_analysis: str) -> str:
    sections = [
        ("Business Idea", state_value(state, "startup_idea", "")),
        ("Market Research", state_value(state, "market_research", "")),
        ("Financial Signals", state_value(state, "financial_signals", "")),
        ("Social Signals", state_value(state, "social_signals", "")),
        ("Competitor Discovery", state_value(state, "competitor_list", "")),
        ("Moat Analysis", state_value(state, "moat_analysis", "")),
        ("Moat Destruction", state_value(state, "moat_destruction", "")),
        ("Moat Builder", state_value(state, "moat_builder", "")),
        ("Investor Narrative", state_value(state, "investor_narrative", "")),
        ("PMF Scorer", final_analysis),
    ]
    return "\n\n".join(f"# {title}\n\n{body}".strip() for title, body in sections)

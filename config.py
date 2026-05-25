import os

from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
ANTHROPIC_MAX_TOKENS = int(os.getenv("ANTHROPIC_MAX_TOKENS", "1800"))
ANTHROPIC_TEMPERATURE = float(os.getenv("ANTHROPIC_TEMPERATURE", "0.2"))

PERPLEXITY_MODEL = os.getenv("PERPLEXITY_MODEL", "sonar-pro")
PERPLEXITY_URL = "https://api.perplexity.ai/chat/completions"

CRUNCHBASE_SEARCH_URL = os.getenv(
    "CRUNCHBASE_SEARCH_URL",
    "https://api.crunchbase.com/api/v4/searches/organizations",
)

REDDIT_SUBREDDITS = [
    "startups",
    "entrepreneur",
    "SaaS",
    "smallbusiness",
    "investing",
    "technology",
]

AGENT_COUNT = 8

PROMPT_PATHS = {
    "market_research": os.path.join("prompts", "market_research.txt"),
    "financial_signal": os.path.join("prompts", "financial_signal.txt"),
    "social_signal": os.path.join("prompts", "social_signal.txt"),
    "competitor_discovery": os.path.join("prompts", "competitor_discovery.txt"),
    "moat_analysis": os.path.join("prompts", "moat_analysis.txt"),
    "moat_destruction": os.path.join("prompts", "moat_destruction.txt"),
    "moat_builder": os.path.join("prompts", "moat_builder.txt"),
    "investor_narrative": os.path.join("prompts", "investor_narrative.txt"),
    "pmf_scorer": os.path.join("prompts", "pmf_scorer.txt"),
}

# Legacy constants kept so old modules still import without breaking.
REPO_ID = "openai/gpt-oss-120b"
TEMPERATURE = 0.7
MAX_NEW_TOKENS = 512
ADVISOR_PROMPT_PATH = os.path.join("prompts", "advisor.txt")
MARKET_ANALYST_PROMPT_PATH = os.path.join("prompts", "market_analyst.txt")
COMPETITOR_ANALYSIS_PROMPT_PATH = os.path.join("prompts", "competitor_analyst_prompt.txt")
RISK_ASSESSOR_PROMPT_PATH = os.path.join("prompts", "risk_assessor.txt")
REPORTS_PATH = "reports"
GRAPH_VISUALIZATION_PATH = os.path.join(REPORTS_PATH, "crucible_graph.png")
ANALYSIS_LIST = ["market_analysis", "competition_analysis", "risk_assessment"]

# Crucible

> Where startup ideas get tested under fire.

Crucible is a 9-agent AI validation engine that puts any business idea through a brutal, evidence-based gauntlet — market, funding, social demand, competitors, moat analysis, moat destruction, moat building, investor narrative — and ends with a GO / CONDITIONAL GO / NO-GO verdict and PMF score out of 100.

Built on LangGraph + Claude Sonnet 4.6, with live signal pulls from Perplexity, Crunchbase, Reddit, and YouTube.

---

## Why Crucible

Most "idea validators" return generic SWOT slop. Crucible runs nine specialised analyst agents in parallel + sequence, each grounded in real-time web signal, and produces a defensible verdict you can show a co-founder or investor.

- **Honest** — bad scores save months of wasted runway
- **Sourced** — every claim ties back to a search citation
- **Adversarial** — agents 5 & 6 model how competitors attack you, and how you attack them back
- **Investor-ready** — output includes a slide-by-slide narrative and target VC list

---

## The 9 Agents

| # | Agent | Role |
|---|-------|------|
| 1 | Market Research | TAM / SAM / SOM, trends, timing |
| 2 | Financial Signal | Funding rounds, investors, profitability |
| 3 | Social Signal | Reddit pain, YouTube demand, influencer pulse |
| 4 | Competitor Discovery | Direct, indirect, adjacent, graveyard |
| 5 | Moat Analysis | Per-competitor moat type, strength, weakness |
| 6 | Moat Destruction | Exact attack vectors against each competitor |
| 7 | Moat Builder | Your defensibility stack + roadmap |
| 8 | Investor Narrative | One-liner, pitch deck, objections, target VCs |
| 9 | PMF Scorer | Final 0–100 score + GO / NO-GO verdict |

**Flow:** `START → [1,2,3,4 parallel] → 5 → 6 → 7 → 8 → 9 → END`

---

## Tech Stack

- **Backend** — FastAPI
- **Agents** — LangGraph StateGraph
- **LLM** — Anthropic Claude Sonnet 4.6
- **Web Search** — Perplexity Sonar Pro
- **Funding Data** — Crunchbase API
- **Social** — Reddit (PRAW) + YouTube Data API v3
- **Frontend** — Streamlit

---

## Quickstart

### 1. Clone

```bash
git clone https://github.com/<you>/crucible.git
cd crucible
```

### 2. Environment

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure

Copy `.env.example` to `.env` and fill in:

```env
ANTHROPIC_API_KEY=
PERPLEXITY_API_KEY=
CRUNCHBASE_API_KEY=
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
REDDIT_USER_AGENT=CrucibleBot/1.0
YOUTUBE_API_KEY=
```

Where to grab keys:
- Anthropic — https://console.anthropic.com/
- Perplexity — https://www.perplexity.ai/settings/api
- Crunchbase — https://data.crunchbase.com/
- Reddit — https://www.reddit.com/prefs/apps
- YouTube — https://console.cloud.google.com/ (enable YouTube Data API v3)

### 4. Run

```bash
# Backend
uvicorn main:app --reload --port 8000

# Frontend (new terminal)
streamlit run app.py
```

Open http://localhost:8501.

---

## Architecture

```
crucible/
├── main.py                  # FastAPI app
├── app.py                   # Streamlit UI
├── config.py                # Env loader + model config
├── graphs/
│   └── workflow.py          # LangGraph StateGraph
├── nodes/                   # 9 agents
│   ├── market_research_agent.py
│   ├── financial_signal_agent.py
│   ├── social_signal_agent.py
│   ├── competitor_discovery_agent.py
│   ├── moat_analysis_agent.py
│   ├── moat_destruction_agent.py
│   ├── moat_builder_agent.py
│   ├── investor_narrative_agent.py
│   └── pmf_scorer.py
├── tools/                   # External signal fetchers
│   ├── perplexity_search.py
│   ├── reddit_signal.py
│   ├── youtube_signal.py
│   └── crunchbase_signal.py
├── state/
│   └── agent_state.py       # Shared TypedDict
├── prompts/                 # Per-agent system prompts
└── tests/
```

---

## API

### `POST /validate`

```json
{
  "idea": "An AI agent that audits SaaS contracts for hidden auto-renewal clauses",
  "business_model": "B2B"
}
```

Returns the full `AgentState` — all 9 agent outputs, PMF score, verdict, and conditions.

### `GET /health`

```json
{ "status": "ok", "agents": 9 }
```

---

## Runtime-Only Mode (No Code)

Don't want to host the stack? `RUNTIME_PROMPT.md` ships a self-contained master prompt you can paste into Claude Code, Codex, or ChatGPT (with web search enabled). It performs the same 9-agent analysis in one shot. Replace `{{STARTUP_IDEA}}` and `{{BUSINESS_MODEL}}` and run.

---

## Output Sample

```
VERDICT: CONDITIONAL GO | PMF: 71/100
Idea: AI auto-renewal auditor for SaaS contracts.

1. Market Research — TAM $4.2B, growing 14% CAGR, timing: right on time...
2. Financial Signal — 17 rounds in space last 24mo, $480M deployed...
3. Social Signal — Strong Reddit pain (r/SaaS, r/sysadmin), 412 complaints...
...
9. PMF Score — 71/100
   Conditions:
     1. Validate ACV ≥ $5K with 5 design partners in 30 days
     2. Confirm <3mo sales cycle vs Vendr/Tropic benchmark
     3. Ship procurement integration before Q3
```

---

## Roadmap

- [ ] PDF report export
- [ ] Multi-idea batch validation
- [ ] Historical idea tracking + diff
- [ ] Founder-fit scoring (8th dimension)
- [ ] Slack / Notion integrations
- [ ] CLI mode (`crucible validate "<idea>"`)

---

## Contributing

PRs welcome. Run tests before submitting:

```bash
pytest tests/
```

Open an issue first for anything beyond a small fix.

---

## License

MIT — see [LICENSE](LICENSE).

---

**Crucible — burn the bad ideas early.**

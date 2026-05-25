import re
import textwrap

import requests
import streamlit as st

from config import BASE_URL


AGENTS = [
    "Market Research",
    "Financial Signals",
    "Social Signals",
    "Competitor Discovery",
    "Moat Analysis",
    "Moat Destruction",
    "Moat Builder",
    "Investor Narrative",
    "PMF Scorer",
]


def _score_color(score: int) -> str:
    if score >= 75:
        return "#16803c"
    if score >= 50:
        return "#b7791f"
    return "#b42318"


def _competitor_rows(text: str) -> list[dict]:
    rows = []
    in_direct = False
    for line in text.splitlines():
        if "DIRECT COMPETITORS" in line.upper():
            in_direct = True
            continue
        if in_direct and line.strip().isupper() and "DIRECT COMPETITORS" not in line.upper():
            break
        if in_direct and "|" in line:
            parts = [part.strip(" -*") for part in line.split("|")]
            if len(parts) >= 2:
                rows.append(
                    {
                        "Name": parts[0],
                        "Pricing": parts[1] if len(parts) > 1 else "",
                        "Users": parts[2] if len(parts) > 2 else "",
                        "Funding": parts[3] if len(parts) > 3 else "",
                        "Key Feature": parts[4] if len(parts) > 4 else "",
                    }
                )
    return rows


def _pdf_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _markdown_to_pdf_bytes(markdown: str) -> bytes:
    lines = []
    for raw_line in markdown.splitlines():
        clean = re.sub(r"[#*_`>]", "", raw_line).strip()
        if not clean:
            lines.append("")
            continue
        lines.extend(textwrap.wrap(clean, width=92) or [""])

    pages = []
    for start in range(0, len(lines), 46):
        y = 760
        commands = ["BT", "/F1 10 Tf", "72 760 Td"]
        for line in lines[start : start + 46]:
            commands.append(f"({_pdf_escape(line[:120])}) Tj")
            commands.append("0 -15 Td")
            y -= 15
        commands.append("ET")
        pages.append("\n".join(commands))

    objects = [
        "<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{' '.join(f'{3 + i * 2} 0 R' for i in range(len(pages)))}] /Count {len(pages)} >>",
    ]
    for index, content in enumerate(pages):
        page_obj = 3 + index * 2
        content_obj = page_obj + 1
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> >> >> "
            f"/Contents {content_obj} 0 R >>"
        )
        objects.append(f"<< /Length {len(content.encode('latin-1', 'ignore'))} >>\nstream\n{content}\nendstream")

    pdf = ["%PDF-1.4"]
    offsets = []
    current = len("%PDF-1.4\n")
    for number, obj in enumerate(objects, start=1):
        offsets.append(current)
        encoded = f"{number} 0 obj\n{obj}\nendobj\n"
        pdf.append(encoded.rstrip("\n"))
        current += len(encoded.encode("latin-1", "ignore"))
    xref_start = current
    xref = ["xref", f"0 {len(objects) + 1}", "0000000000 65535 f "]
    xref.extend(f"{offset:010d} 00000 n " for offset in offsets)
    trailer = [
        "trailer",
        f"<< /Size {len(objects) + 1} /Root 1 0 R >>",
        "startxref",
        str(xref_start),
        "%%EOF",
    ]
    return ("\n".join(pdf + xref + trailer)).encode("latin-1", "ignore")


def _render_markdown_section(title: str, body: str):
    st.subheader(title)
    st.markdown(body or "_No output returned._")


def main():
    st.set_page_config(page_title="Crucible", layout="wide", page_icon=":fire:")
    st.title("Crucible")
    st.caption("9-agent startup idea validation engine — tested under fire")

    with st.container():
        idea = st.text_area("Describe your business idea", height=160)
        business_model = st.selectbox("Business model", ["B2B SaaS", "D2C", "Marketplace", "Other"])
        run = st.button("Validate My Idea", type="primary")

    if run:
        if not idea.strip():
            st.error("Enter a business idea.")
            return

        progress = st.progress(0)
        status = st.empty()
        agent_grid = st.columns(3)
        for index, agent in enumerate(AGENTS):
            agent_grid[index % 3].info(agent)

        with st.spinner("Running validation agents"):
            try:
                status.write("Running full validation pipeline...")
                response = requests.post(
                    f"{BASE_URL}/validate",
                    json={"idea": idea, "business_model": business_model},
                    timeout=900,
                )
                progress.progress(100)
            except requests.exceptions.ConnectionError:
                st.error("Unable to connect to the Crucible API. Start FastAPI on port 8000.")
                return
            except requests.exceptions.RequestException as exc:
                st.error(f"Request failed: {exc}")
                return

        if response.status_code != 200:
            st.error(f"API error: {response.status_code} - {response.text}")
            return

        result = response.json()
        st.session_state["result"] = result

    result = st.session_state.get("result")
    if not result:
        return

    score = int(result.get("pmf_score") or 0)
    verdict = result.get("verdict") or "Unknown"
    color = _score_color(score)

    st.divider()
    left, middle, right = st.columns([1, 1, 2])
    left.markdown(f"<h1 style='color:{color}; margin:0'>{score}/100</h1>", unsafe_allow_html=True)
    middle.metric("Final Verdict", verdict)
    right.markdown("### Conditions")
    conditions = result.get("conditions") or []
    right.markdown("\n".join(f"- {item}" for item in conditions) if conditions else "_No conditions parsed._")

    tab_labels = [
        "A Market Overview",
        "B Financial Signals",
        "C Social Signals",
        "D Competitor Map",
        "E Moat Analysis",
        "F Destroy Competitors",
        "G Your Moats",
        "H Investor Narrative",
        "I PMF Score",
    ]
    tabs = st.tabs(tab_labels)
    with tabs[0]:
        _render_markdown_section("Market Overview", result.get("market_research", ""))
    with tabs[1]:
        _render_markdown_section("Financial Signals", result.get("financial_signals", ""))
    with tabs[2]:
        st.info("Social demand is the highest-weighted signal in the final PMF score.")
        _render_markdown_section("Social Signals", result.get("social_signals", ""))
    with tabs[3]:
        rows = _competitor_rows(result.get("competitor_list", ""))
        if rows:
            st.dataframe(rows, use_container_width=True)
        _render_markdown_section("Competitor Discovery", result.get("competitor_list", ""))
    with tabs[4]:
        _render_markdown_section("Moat Analysis", result.get("moat_analysis", ""))
    with tabs[5]:
        st.warning("Attack vectors are strategic hypotheses. Validate legality, ethics, and feasibility before execution.")
        _render_markdown_section("How to Destroy Competitors", result.get("moat_destruction", ""))
    with tabs[6]:
        _render_markdown_section("Your Moats to Build", result.get("moat_builder", ""))
    with tabs[7]:
        _render_markdown_section("Investor Narrative", result.get("investor_narrative", ""))
    with tabs[8]:
        _render_markdown_section("PMF Score", result.get("full_report", ""))

    report = result.get("full_report", "")
    st.download_button(
        "Download Full Report as PDF",
        data=_markdown_to_pdf_bytes(report),
        file_name="crucible_validation_report.pdf",
        mime="application/pdf",
    )

    errors = result.get("errors") or []
    if errors:
        with st.expander("Agent/API errors"):
            for error in errors:
                st.write(error)


if __name__ == "__main__":
    main()

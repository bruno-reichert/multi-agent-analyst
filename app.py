import uuid
import streamlit as st
from src.graph import app as analyst_graph

# Page configuration
st.set_page_config(
    page_title="Multi-Agent Market Research Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for Executive Look
st.markdown("""
<style>
    .report-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.2rem;
    }
    .report-subtitle {
        font-size: 1.05rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background-color: #F8FAFC;
        border-radius: 8px;
        padding: 12px;
        border: 1px solid #E2E8F0;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar: Architecture & Invariants
with st.sidebar:
    st.title("⚙️ System Architecture")
    st.caption("The 24 Hours of LeMons Multi-Agent Engine")
    
    st.markdown("""
    **Core Engine:**
    - 🧠 **Strategist:** Google Gemini Flash (Query & Synthesis)
    - 🌐 **Researcher:** Tavily Search (Strict Token Diet)
    - 🧮 **Quant Engine:** Sandboxed AST Python Math
    - ⚖️ **Grader:** Groq Llama/GPT-OSS (JSON Evaluator)
    
    **Operational Guardrails:**
    - Hard loop ceiling: Max 1 revision
    - Context-pruned snippets ($\le 350$ chars)
    - 100% telemetry traced in LangSmith
    """)
    
    st.divider()
    st.info("💡 **Tip:** Ask specific competitive questions with companies, dates, or quantitative metrics.")

# Header
st.markdown('<div class="report-title">📊 Autonomous Market Research Analyst</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="report-subtitle">Self-auditing, multi-agent consulting cell for rapid executive intelligence.</div>', 
    unsafe_allow_html=True
)

# Preset scenario selector or custom input
PRESETS = [
    "Custom Brief...",
    "Nubank vs Banco Inter: Customer growth and profitability in late 2024",
    "Mercado Livre vs Amazon: Logistics investment and delivery speed in Brazil 2024",
    "BYD Brazil Expansion: Electric vehicle sales, market share and factory investment 2024"
]

selected_preset = st.selectbox("🎯 Choose a preset scenario or enter your own:", PRESETS)

if selected_preset == "Custom Brief...":
    topic_input = st.text_input("Enter strategic topic or competitive brief:", placeholder="e.g., Nubank Q3 2024 performance vs traditional banks")
else:
    topic_input = st.text_input("Strategic topic or competitive brief:", value=selected_preset)

run_button = st.button("🚀 Run Market Analysis", type="primary", use_container_width=True)

# Main Execution Flow
if run_button and topic_input.strip():
    thread_id = str(uuid.uuid4())
    
    initial_state = {
        "topic": topic_input.strip(),
        "search_query": "",
        "math_task": "",
        "research_snippets": [],
        "math_result": None,
        "draft_memo": "",
        "critique": None,
        "revision_count": 0,
        "final_memo": ""
    }

    config = {
        "configurable": {"thread_id": thread_id},
        "metadata": {
            "source": "streamlit-web-ui",
            "topic": topic_input.strip()
        }
    }

    with st.status("🤖 Consulting cell active...", expanded=True) as status:
        st.write("🧠 **Strategist:** Formulating research query and quantitative tasks...")
        
        # Execute graph
        output = analyst_graph.invoke(initial_state, config=config)
        
        revisions = output.get("revision_count", 0)
        if revisions > 0:
            st.write(f"⚖️ **Grader:** Issued critique. Strategist completed {revisions} targeted revision loop.")
        else:
            st.write("⚖️ **Grader:** Draft passed fact-check on first pass.")
            
        st.write("📝 **Strategist:** Synthesizing verified Executive Briefing Memo...")
        status.update(label="✅ Analysis complete!", state="complete", expanded=False)

    # Deliverables & Display Tabs
    tab_memo, tab_evidence, tab_telemetry = st.tabs(["📄 Executive Memo", "🔍 Grounded Evidence", "📊 Run Telemetry"])

    with tab_memo:
        st.markdown(output.get("final_memo", "No memo generated."))
        st.download_button(
            label="📥 Download Memo (Markdown)",
            data=output.get("final_memo", ""),
            file_name=f"executive_memo_{thread_id[:8]}.md",
            mime="text/markdown"
        )

    with tab_evidence:
        st.subheader("External Market Evidence Gathered")
        snippets = output.get("research_snippets", [])
        if snippets:
            for i, snip in enumerate(snippets, 1):
                st.info(f"**Evidence #{i}:**\n\n{snip}")
        else:
            st.write("No snippets retained.")

        if output.get("math_result"):
            st.success(f"**Deterministic Math Computation:** `{output['math_result']}`")

    with tab_telemetry:
        col1, col2, col3 = st.columns(3)
        col1.metric("Revisions Taken", f"{output.get('revision_count', 0)} / 1")
        col2.metric("Evidence Sources", len(output.get("research_snippets", [])))
        col3.metric("Quant Computation", "Yes" if output.get("math_result") else "None")
        
        st.caption(f"LangSmith Thread ID: `{thread_id}`")

elif run_button:
    st.warning("Please enter a research topic to begin.")
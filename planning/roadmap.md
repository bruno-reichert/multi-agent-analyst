# 🗺️ Project Roadmap: Multi-Agent Market Research Analyst
### *"The Geo Metro Survival Route: Zero Feature Creep, Zero 429s"*

---

## 🎯 Ground Rules for the Road
1. **No Scope Creep:** We do not add Slack bots, PDF parsers, Discord integrations, or vector databases. We build exactly what is on the roadmap.
2. **Test as We Drive:** Every phase has a concrete sanity check. We do not advance until the current step runs without throwing errors.
3. **Respect the Quotas:** Never run unbounded test loops. Single inputs only during local debugging.

---

## 📍 Phase 1: Environment & Project Scaffolding
*Goal: Set up the workspace using `uv`, configure API credentials, and verify basic imports without dependency clashes.*

- [X] **1.1. Workspace Initialization**
  - Initialize project root using `uv venv` and configure `pyproject.toml`.
  - Add core dependencies: `langgraph`, `langchain-core`, `langchain-google-genai`, `langchain-groq`, `tavily-python`, `pydantic`, `pytest`, `python-dotenv`.
  - Run editable install: `uv pip install -e .` (Rule #14).
- [X] **1.2. Environment Configuration & Sanitization**
  - Create `.env` template (`GEMINI_API_KEY`, `GROQ_API_KEY`, `TAVILY_API_KEY`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT=multi-agent-analyst`).
  - Create `src/config.py` to centralize model slugs, token constraints (`MAX_SNIPPET_LEN = 350`, `MAX_SEARCH_RESULTS = 2`), and client initialization.
- [X] **1.3. Sanity Check**
  - Run a lightweight script validating that Gemini and Groq respond with a 5-word test string via `uv run python -c "..."`.

---

## 📍 Phase 2: Core Tools & State Modeling
*Goal: Build the deterministic primitives (safe math + pruned search) and define the central TypedDict.*

- [X] **2.1. Central State Definition (`src/state.py`)**
  - Implement `AnalystState` with strict typing (`topic`, `search_query`, `math_task`, `research_snippets`, `math_result`, `draft_memo`, `critique`, `revision_count`, `final_memo`).
- [X] **2.2. Tavily Pruning Tool (`src/tools/search.py`)**
  - Implement `run_pruned_search(query: str) -> List[str]`.
  - Enforce Rule #5: Cap `max_results=2` and hard slice each snippet `content[:350]`.
- [X] **2.3. Safe Quant Tool (`src/tools/calculator.py`)**
  - Implement a deterministic, sandboxed arithmetic evaluator (using Python's `math` / AST parsing or simple evaluation) for calculating percentages, variances, and growth rates without LLM hallucinations.
- [X] **2.4. Sanity Check**
  - Run unit tests verifying Tavily returns truncated strings and the calculator evaluates `"((105 - 80) / 80) * 100"` to `31.25%` accurately without external LLM calls.

---

## 📍 Phase 3: Node Implementation & Model Sharding
*Goal: Build the three distinct agent nodes with specialized prompts and model routing.*

- [X] **3.1. Node 1: The Strategist (`src/nodes/strategist.py`)**
  - Engine: Google Gemini (`gemini-2.5-flash` or `gemini-1.5-flash`).
  - Logic: Ingests `topic` (and optional `critique`). Outputs 1 targeted search query and 1 required math computation. On revision/completion, synthesizes the final memo.
- [X] **3.2. Node 2: Researcher & Quant Node (`src/nodes/researcher.py`)**
  - Engine: Deterministic Python execution + Groq draft synthesis.
  - Logic: Calls `run_pruned_search()`, executes `calculator`, and formats raw facts into a clean structured draft.
- [X] **3.3. Node 3: Grader & Editor (`src/nodes/grader.py`)**
  - Engine: Groq (`openai/gpt-oss-20b` or `qwen/qwen3.8-27b`).
  - Logic: Compares `draft_memo` against `research_snippets` and `math_result`. Returns `STATUS: PASS` or `STATUS: RETRY - [concise reason]`.
- [X] **3.4. Sanity Check**
  - Run each node function in isolation with mocked inputs to ensure no JSON crashes, prompt overflows, or schema errors.

---

## 📍 Phase 4: Graph Assembly & The LeMons Circuit Breaker
*Goal: Wire nodes into a LangGraph `StateGraph`, configure conditional edges, and enforce loop ceilings.*

- [X] **4.1. Graph Wiring (`src/graph.py`)**
  - Instantiate `StateGraph(AnalystState)`.
  - Add nodes: `strategist`, `researcher`, `grader`.
  - Set entry point to `strategist`.
- [X] **4.2. Conditional Router & Safety Brake**
  - Implement routing function `should_continue(state: AnalystState) -> str`.
  - Condition: If `STATUS: PASS` OR `revision_count >= 1` -> route to `END`.
  - Else -> increment `revision_count` and route back to `strategist`.
- [X] **4.3. Sanity Check**
  - Compile graph and run an end-to-end dry run with a fixed business prompt (e.g., *"Compare Nubank and Inter customer additions Q3 2024"*).
  - Inspect trace in LangSmith to verify execution took $\le 4$ total steps.

---

## 📍 Phase 5: Test Suite Consolidation & LangSmith Telemetry
*Goal: Consolidate all ad-hoc test scripts into a unified Pytest test suite inside `tests/` and collect portfolio-ready LangSmith traces.*

- [X] **5.1. Test Suite Refactor (`tests/`)**
  - Migrate and clean up loose root scripts (`test_tools.py`, `test_nodes_flow.py`, `test_graph_run.py`) into the official `tests/` package:
    - `tests/test_tools.py`: Unit tests for AST calculator and Tavily token-diet pruning.
    - `tests/test_nodes.py`: Unit tests for individual node contracts (Strategist, Researcher, Grader).
    - `tests/test_graph_execution.py`: Integration test verifying the compiled graph runs end-to-end and respects the hard circuit breaker (`revision_count <= 1`).
  - Verify full test suite passes cleanly via `uv run pytest`.
  - Remove obsolete temporary root scripts.
- [X] **5.2. Telemetry & Golden Set Verification**
  - Run 3 distinct market research test runs with unique `uuid4()` thread IDs to populate LangSmith:
    1. Direct comparison (e.g., *"Nubank vs. Banco Inter customer additions Q3 2024"*).
    2. Retail / E-commerce competitive analysis (e.g., *"Mercado Livre vs. Amazon Brasil logistics expansion 2024"*).
    3. Quantitative calculation trigger (testing the AST calculator via an explicit growth rate question).
  - Inspect LangSmith traces to confirm zero 429 errors, deterministic loop braking, and sub-2,500 token consumption per run.
  - Export run URLs or capture trace screenshots for portfolio inclusion.

---

## 📍 Phase 6: Interactive Frontend & Deployment Interface
*Goal: Build a clean, accessible UI on top of the compiled LangGraph agent so recruiters and users can run live market research tasks.*

- [X] **6.1. Interface Architecture Selection**
  - Build a lightweight, responsive interface (Streamlit, Gradio, or FastAPI + Tailwind HTML) with minimal deployment friction.
  - Implement form controls:
    - Research topic input field.
    - Real-time execution log or step indicator (Strategist Planning $\rightarrow$ Pruned Research $\rightarrow$ Fact-Check Grading $\rightarrow$ Executive Synthesis).
    - Rich Markdown memo renderer with source citations.
    - Execution metrics box (Revisions taken, Snippets analyzed, Math computed).
- [X] **6.2. Deployment Configuration**
  - Configure production start script in `pyproject.toml` or Procfile for deployment (e.g., Render, Streamlit Community Cloud, or Hugging Face Spaces).
  - Ensure all environment variables are securely injected without leaking keys.
  - Perform live cloud deployment sanity check.

---

## 📍 Phase 7: Portfolio Packaging & Executive Documentation
*Goal: Polish the repository into a top-tier portfolio showcase that highlights your engineering discipline and business acumen.*

- [ ] **7.1. Executive Portfolio README (`README.md`)**
  - **The Hook:** Executive summary framing the system as an autonomous, self-auditing corporate research cell.
  - **Architecture Diagram:** ASCII/Mermaid diagram showing the 3-node cyclic topology, circuit breaker edge, and multi-provider quota sharding (Gemini + Groq + Tavily).
  - **Engineering Guardrails (The Geo Metro Stack):** Detailed explanation of how rate limits, context windows, and arithmetic hallucinations were solved deterministically.
  - **Sample Output:** Side-by-side display of the input topic, gathered web evidence, and the final synthesized Executive Briefing Memo.
  - **Observability:** Embedded LangSmith trace screenshots showing token counts, node latency, and grader decision points.
  - **Quickstart Guide:** Exact, reproducible setup steps using `uv`.
- [ ] **7.2. Final Repository Sanitization & Release**
  - Verify `.gitignore` strictly protects `.env`, virtual environments, and caches.
  - Confirm all links (GitHub, live demo, portfolio) are accurate.
  - Tag release `v1.0.0` on GitHub.
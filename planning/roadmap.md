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

- [ ] **2.1. Central State Definition (`src/state.py`)**
  - Implement `AnalystState` with strict typing (`topic`, `search_query`, `math_task`, `research_snippets`, `math_result`, `draft_memo`, `critique`, `revision_count`, `final_memo`).
- [ ] **2.2. Tavily Pruning Tool (`src/tools/search.py`)**
  - Implement `run_pruned_search(query: str) -> List[str]`.
  - Enforce Rule #5: Cap `max_results=2` and hard slice each snippet `content[:350]`.
- [ ] **2.3. Safe Quant Tool (`src/tools/calculator.py`)**
  - Implement a deterministic, sandboxed arithmetic evaluator (using Python's `math` / AST parsing or simple evaluation) for calculating percentages, variances, and growth rates without LLM hallucinations.
- [ ] **2.4. Sanity Check**
  - Run unit tests verifying Tavily returns truncated strings and the calculator evaluates `"((105 - 80) / 80) * 100"` to `31.25%` accurately without external LLM calls.

---

## 📍 Phase 3: Node Implementation & Model Sharding
*Goal: Build the three distinct agent nodes with specialized prompts and model routing.*

- [ ] **3.1. Node 1: The Strategist (`src/nodes/strategist.py`)**
  - Engine: Google Gemini (`gemini-2.5-flash` or `gemini-1.5-flash`).
  - Logic: Ingests `topic` (and optional `critique`). Outputs 1 targeted search query and 1 required math computation. On revision/completion, synthesizes the final memo.
- [ ] **3.2. Node 2: Researcher & Quant Node (`src/nodes/researcher.py`)**
  - Engine: Deterministic Python execution + Groq draft synthesis.
  - Logic: Calls `run_pruned_search()`, executes `calculator`, and formats raw facts into a clean structured draft.
- [ ] **3.3. Node 3: Grader & Editor (`src/nodes/grader.py`)**
  - Engine: Groq (`openai/gpt-oss-20b` or `qwen/qwen3.8-27b`).
  - Logic: Compares `draft_memo` against `research_snippets` and `math_result`. Returns `STATUS: PASS` or `STATUS: RETRY - [concise reason]`.
- [ ] **3.4. Sanity Check**
  - Run each node function in isolation with mocked inputs to ensure no JSON crashes, prompt overflows, or schema errors.

---

## 📍 Phase 4: Graph Assembly & The LeMons Circuit Breaker
*Goal: Wire nodes into a LangGraph `StateGraph`, configure conditional edges, and enforce loop ceilings.*

- [ ] **4.1. Graph Wiring (`src/graph.py`)**
  - Instantiate `StateGraph(AnalystState)`.
  - Add nodes: `strategist`, `researcher`, `grader`.
  - Set entry point to `strategist`.
- [ ] **4.2. Conditional Router & Safety Brake**
  - Implement routing function `should_continue(state: AnalystState) -> str`.
  - Condition: If `STATUS: PASS` OR `revision_count >= 1` -> route to `END`.
  - Else -> increment `revision_count` and route back to `strategist`.
- [ ] **4.3. Sanity Check**
  - Compile graph and run an end-to-end dry run with a fixed business prompt (e.g., *"Compare Nubank and Inter customer additions Q3 2024"*).
  - Inspect trace in LangSmith to verify execution took $\le 4$ total steps.

---

## 📍 Phase 5: Verification, LangSmith Telemetry & Testing
*Goal: Validate that the system runs repeatedly without quota failure and collect portfolio-ready traces.*

- [ ] **5.1. Automated Test Suite (`tests/test_graph_execution.py`)**
  - Write Pytest integration tests using clean `thread_id = str(uuid7())` (Rule #6).
  - Verify that edge-case retries terminate cleanly on step 2 without infinite loops.
- [ ] **5.2. Telemetry & Trace Golden Set**
  - Run 3 distinct market research scenarios across Brazilian and US fintech/retail sectors.
  - Tag and bookmark successful traces in LangSmith for portfolio display.

---

## 📍 Phase 6: Portfolio Packaging & Documentation
*Goal: Position the project cleanly on GitHub to impress technical hiring managers and recruiters.*

- [ ] **6.1. Root README.md**
  - Structure: Executive Summary $\rightarrow$ Architecture Diagram $\rightarrow$ Token Economy & Rate-Limit Strategy $\rightarrow$ Sample Output Memo $\rightarrow$ LangSmith Telemetry Screenshots $\rightarrow$ Quickstart Guide.
  - Emphasize the business-grade problem solved: automated desk research with audited, hallucination-free financial metrics.
- [ ] **6.2. Clean Repository Release**
  - Verify `.gitignore` strictly protects `.env`, virtual environments, and local caches.
  - Final push to GitHub repository `multi-agent-analyst`.
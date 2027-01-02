# 📊 Autonomous Multi-Agent Market Research Analyst

An autonomous, self-auditing corporate consulting cell built with **LangGraph**, **Google Gemini**, **Groq**, **Tavily**, and **Streamlit**. 

Designed to turn high-level strategic questions into cited, quantitatively verified executive briefing memos—while operating reliably under strict free-tier API constraints.

---

## 🎯 Business Problem & Solution

**The Problem:** Traditional desk research requires analysts to spend hours gathering competitor earnings, cross-checking numbers across fragmented news sources, calculating growth ratios, and drafting executive summaries. Standard LLM wrappers fail at this because they hallucinate math, ingest bloated web pages that exceed token limits, and lack fact-checking loops.

**The Solution:** This system orchestrates a specialized **3-Node Cyclic Agent Graph**:
1. **The Strategist (`Google Gemini 3.5 Flash-Lite`):** Acts as a Senior Strategy Director—formulating targeted research briefs and synthesizing the final boardroom-ready executive memo.
2. **The Researcher & Quant Engine (`Tavily + Sandboxed AST + Groq`):** Dynamically fetches external market evidence, runs deterministic arithmetic inside a sandboxed Python Abstract Syntax Tree (zero LLM math hallucinations), and drafts preliminary findings.
3. **The Editorial Grader (`Groq GPT-OSS-20B`):** Acts as an internal skeptic/fact-checker—validating the draft against source snippets via strict JSON schema evaluation and triggering a targeted revision loop if claims lack grounding.

---

## 🏗️ Graph Architecture & Control Flow

To avoid unconstrained agent swarms and infinite rate-limit loops, the architecture implements a **deterministic cyclic state graph with a hard circuit breaker**:

```text
                  ┌───────────────────────┐
                  │      User Brief       │
                  └───────────┬───────────┘
                              │
                              ▼
                  ┌───────────────────────┐
                  │   1. The Strategist   │ ◄────────────────┐
                  │ (Gemini: Plan Query)  │                  │
                  └───────────┬───────────┘                  │
                              │                              │
                              ▼                              │
                  ┌───────────────────────┐                  │
                  │ 2. Researcher & Quant │                  │
                  │(Tavily + AST + Groq)  │                  │
                  └───────────┬───────────┘                  │
                              │                              │
                              ▼                              │
                  ┌───────────────────────┐                  │
                  │ 3. Editorial Grader   │                  │
                  │  (Groq: JSON Audit)   │                  │
                  └───────────┬───────────┘                  │
                              │                              │
                     [ Circuit Breaker ]                     │
                              │                              │
           ┌──────────────────┴──────────────────┐           │
           │                                     │           │
     [STATUS: PASS]                    [STATUS: RETRY]       │
           OR                                    AND         │
  [revision_count >= 1]                 [revision_count == 0] │
           │                                     │           │
           ▼                                     └───────────┘
 ┌───────────────────┐                         (Max 1 Loop Brake)
 │   Synthesizer     │
 │ (Executive Memo)  │
 └─────────┬─────────┘
           │
           ▼
      [ DELIVER ]
```

---

## 🛡️ Engineering Guardrails ("Free-Tier Production Discipline")

Built to run reliably on strict rate-limited infrastructure without throwing `HTTP 429` bursts:

* **Cross-Provider Quota Sharding:** Workloads are sharded across independent API pools—Google Gemini handles large-context planning and synthesis, while Groq handles ultra-low-latency drafting and JSON grading.
* **Aggressive Token Diet:** External web results from Tavily are strictly capped at `max_results=2` and hard-truncated at $\le 450$ total characters per snippet (preventing context-window inflation).
* **Hard Circuit Breaker (`MAX_REVISIONS = 1`):** Enforces a deterministic upper bound of 1 self-correction loop, eliminating runaway conversational loops and capping maximum LLM invocations per run.
* **Deterministic AST Math Sandboxing:** Financial ratios and growth rates are computed via an isolated Python `ast` arithmetic parser (`src/tools/calculator.py`), eliminating `eval()` vulnerabilities and LLM arithmetic hallucinations.
* **Groq JSON-Mode Compliance:** Structured output grading uses explicit JSON system instructions (`method="json_mode"`) to bypass open-weight tool-call namespace collisions.

---

## 📄 Sample Output: Executive Briefing Memo

**Input Brief:** *"Mercado Livre vs Amazon: Logistics investment and delivery speed in Brazil 2024"*

> **TO:** Executive Leadership  
> **FROM:** Strategy Directorate  
> **SUBJECT:** Mercado Livre vs. Amazon: 2024 Logistics Capital Expenditure & Delivery Speed War in Brazil  
>
> The battle for Brazilian e-commerce supremacy has entered an aggressive capital expenditure (CapEx) phase defined by logistics scaling and ultra-fast delivery.
>
> Mercado Livre has seized the initiative, deploying a massive infrastructure offensive backed by a portion of its **R$ 23 billion investment** announced in 2024 *(O Antagonista)*. This capital is specifically earmarked to double its logistics footprint, neutralizing regional delivery bottlenecks and tightening transit times nationwide.
>
> Simultaneously, Amazon is aggressively defending its turf. In 2024, the tech giant poured over **R$ 13.6 billion** into Brazil *(Tecnologia & Logística)*. Amazon's strategy prioritizes urban density, leveraging these funds to scale same-day and few-hour delivery windows across metropolitan powerhouses like São Paulo and Rio de Janeiro, while simultaneously bolstering third-party seller ecosystems.
>
> **Strategic Takeaway:**  
> To win the Brazilian market, Mercado Livre must convert its broader logistics expansion into hyper-local urban speed, neutralizing Amazon's advantage in same-day delivery without diluting its nationwide fulfillment margins.

---

## 🔍 Observability & Testing

* **LangSmith Tracing:** Every run generates an isolated `uuid4()` thread trace tracking node latency, token usage, and grader pass/fail transitions. Benchmark runs consistently execute end-to-end in **8–16 seconds**.
* **Automated Test Suite (`pytest`):** Full unit and integration coverage for AST math safety, snippet token truncation, isolated node contracts, and end-to-end circuit breaker validation.

```bash
uv run pytest -v
```

---

## 🛠️ Tech Stack

* **Orchestration:** LangGraph, LangChain Core
* **LLMs & Search:** Google Gemini (`gemini-3.5-flash-lite`), Groq (`openai/gpt-oss-20b`), Tavily Search API
* **Observability:** LangSmith
* **Frontend & Packaging:** Streamlit, Docker, `uv`, Pydantic, Pytest

---

## 🚀 Quickstart

### 1. Clone & Install Dependencies (`uv`)
```bash
git clone https://github.com/bruno-reichert/multi-agent-analyst.git
cd multi-agent-analyst

# Create virtual environment and install dependencies
uv venv
uv pip install -e ".[dev]"
```

### 2. Configure Environment Variables
Create a `.env` file in the root directory:
```dotenv
GOOGLE_API_KEY=your_gemini_api_key
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key

# LangSmith Telemetry (Optional)
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=multi-agent-analyst
```

### 3. Run the Interactive App
```bash
uv run streamlit run app.py
```

### 4. Run via Docker
```bash
docker build -t multi-agent-analyst .
docker run -p 8501:8501 --env-file .env multi-agent-analyst
```

---

## 👤 Author

**Bruno Benno Reichert**  
Bachelor of Business Administration (UFRGS) | AI & Backend Engineer  
[Portfolio](https://bruno-reichert.github.io/portfolio-page) • [LinkedIn](https://linkedin.com/in/brunobennoreichert) • [GitHub](https://github.com/bruno-reichert)
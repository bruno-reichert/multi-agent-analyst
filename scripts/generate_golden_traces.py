import uuid
import time
from src.graph import app

SCENARIOS = [
    {
        "name": "Fintech Duopoly: Nubank vs Inter",
        "topic": "Nubank vs Banco Inter customer growth and profit in late 2024",
        "tags": ["fintech", "banking", "golden-set"]
    },
    {
        "name": "E-Commerce Logistics: Mercado Livre vs Amazon Brasil",
        "topic": "Mercado Livre logistics investment and delivery speed vs Amazon in Brazil 2024",
        "tags": ["ecommerce", "logistics", "golden-set"]
    },
    {
        "name": "EV Market Disruption: BYD Brazil Expansion",
        "topic": "BYD electric vehicle sales market share and factory investment in Brazil 2024",
        "tags": ["automotive", "ev", "golden-set"]
    }
]

def run_golden_set():
    print("=" * 65)
    print("🌟 RUNNING GOLDEN SET GENERATION FOR LANGSMITH TELEMETRY")
    print("=" * 65)

    for i, sc in enumerate(SCENARIOS, 1):
        print(f"\n[{i}/3] Scenario: {sc['name']}")
        print(f"Topic: {sc['topic']}")

        initial_state = {
            "topic": sc["topic"],
            "search_query": "",
            "math_task": "",
            "research_snippets": [],
            "math_result": None,
            "draft_memo": "",
            "critique": None,
            "revision_count": 0,
            "final_memo": ""
        }

        # Rule #6: Fresh unique thread_id per task
        thread_id = str(uuid.uuid4())
        config = {
            "configurable": {"thread_id": thread_id},
            "metadata": {
                "scenario_name": sc["name"],
                "project": "multi-agent-analyst",
                "environment": "golden-set"
            },
            "tags": sc["tags"]
        }

        start_time = time.time()
        output = app.invoke(initial_state, config=config)
        elapsed = time.time() - start_time

        print(f"✅ Completed in {elapsed:.2f}s | Revisions: {output.get('revision_count', 0)}")
        print("Executive Memo Summary:")
        print(output.get("final_memo", "")[:200] + "...\n")
        print("-" * 65)

        # Small 2s pause to be courteous to Gemini/Groq free tier rate limiters
        if i < len(SCENARIOS):
            time.sleep(2)

    print("\n🎉 All 3 Golden Traces successfully sent to LangSmith!")
    print("Check your dashboard at https://smith.langchain.com")

if __name__ == "__main__":
    run_golden_set()
import uuid
from src.graph import app

def run_test():
    print("=" * 60)
    print("🏎️ TESTING COMPILED LE MONS GRAPH EXECUTION")
    print("=" * 60)

    initial_state = {
        "topic": "Nubank customer growth and profitability in 2024",
        "search_query": "",
        "math_task": "",
        "research_snippets": [],
        "math_result": None,
        "draft_memo": "",
        "critique": None,
        "revision_count": 0,
        "final_memo": ""
    }

    # Rule #6: Unique thread_id per execution
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}

    print("🚀 Invoking graph...")
    final_output = app.invoke(initial_state, config=config)

    print("\n" + "=" * 60)
    print("🏁 EXECUTION COMPLETE! FINAL DELIVERABLE:")
    print("=" * 60)
    print(final_output.get("final_memo", "No memo generated!"))
    print("\nMetadata summary:")
    print(f"- Total revisions taken: {final_output.get('revision_count', 0)}")
    print(f"- Snippets analyzed: {len(final_output.get('research_snippets', []))}")
    print(f"- Math calculated: {final_output.get('math_result', 'None')}")

if __name__ == "__main__":
    run_test()
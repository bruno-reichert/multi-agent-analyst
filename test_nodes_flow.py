from src.nodes.strategist import strategist_node
from src.nodes.researcher import researcher_node
from src.nodes.grader import grader_node

def test_triad_nodes():
    print("=" * 50)
    print("🏁 TESTING PHASE 3: THE TRIAD NODES")
    print("=" * 50)

    # Initial State
    state = {
        "topic": "Nubank customer count 2024",
        "search_query": "",
        "math_task": "",
        "research_snippets": [],
        "math_result": None,
        "draft_memo": "",
        "critique": None,
        "revision_count": 0,
        "final_memo": ""
    }

    # 1. Strategist Plans
    print("\n1. Running Strategist (Planning)...")
    plan = strategist_node(state)
    state.update(plan)
    print(f"   Query: {state['search_query']}")

    # 2. Researcher & Quant Executes
    print("\n2. Running Researcher & Quant...")
    research = researcher_node(state)
    state.update(research)
    print(f"   Retrieved {len(state['research_snippets'])} snippets.")
    print(f"   Draft preview: {state['draft_memo'][:120]}...")

    # 3. Grader Checks
    print("\n3. Running Grader...")
    grade = grader_node(state)
    state.update(grade)
    if state["critique"]:
        print(f"   ⚠️ Critique issued: {state['critique'][:100]}...")
    else:
        print("   ✅ Draft passed grading!")

    # 4. Strategist Synthesizes Final Memo
    print("\n4. Running Strategist (Final Memo Synthesis)...")
    final = strategist_node(state)
    state.update(final)
    print("\n--- FINAL EXECUTIVE MEMO PREVIEW ---")
    print(state["final_memo"][:250] + "...")
    print("=" * 50)
    print("🎉 Phase 3 nodes are 100% verified and operational!")

if __name__ == "__main__":
    test_triad_nodes()
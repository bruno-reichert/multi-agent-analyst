from src.tools.calculator import calculate_metric
from src.tools.search import run_pruned_search

def test_phase_2():
    print("1. Testing Calculator...")
    expr = "((110 - 80) / 80) * 100"
    res = calculate_metric(expr)
    print(f"   Expr: {expr} = {res}%")
    assert res == "37.50", f"Expected 37.50, got {res}"
    print("   ✅ Calculator works!")

    print("\n2. Testing Pruned Search length constraints...")
    snippets = run_pruned_search("Banco Inter active clients 2024")
    assert len(snippets) <= 2, "Too many snippets returned!"
    for s in snippets:
        assert len(s) <= 500, "Snippet breached strict token diet!"
    print(f"   ✅ Returned {len(snippets)} snippets under strict token limits!")

    print("\n🏁 Phase 2 complete and verified!")

if __name__ == "__main__":
    test_phase_2()
import pytest
from src.tools.calculator import calculate_metric
from src.tools.search import run_pruned_search
from src.config import MAX_SEARCH_RESULTS

def test_calculator_basic_arithmetic():
    expr = "((110 - 80) / 80) * 100"
    result = calculate_metric(expr)
    assert result == "37.50", f"Expected '37.50', got {result}"

def test_calculator_empty_expression():
    result = calculate_metric("")
    assert result == "No calculation required"

def test_calculator_invalid_expression():
    result = calculate_metric("10 / 0")
    assert "error" in result.lower()

def test_tavily_search_token_diet():
    query = "Nubank Banco Inter 2024"
    snippets = run_pruned_search(query)
    
    assert isinstance(snippets, list)
    assert len(snippets) <= MAX_SEARCH_RESULTS
    
    # Invariant: Each snippet formatted string must not exceed 450 chars
    for s in snippets:
        assert len(s) <= 450, f"Snippet exceeded length ceiling: {len(s)} chars"
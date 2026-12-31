import uuid
import pytest
from src.graph import app
from src.config import MAX_REVISIONS

def test_full_graph_execution_and_circuit_breaker():
    initial_state = {
        "topic": "Banco Inter active client count late 2024",
        "search_query": "",
        "math_task": "",
        "research_snippets": [],
        "math_result": None,
        "draft_memo": "",
        "critique": None,
        "revision_count": 0,
        "final_memo": ""
    }
    
    # Rule #6: Unique thread_id
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    final_output = app.invoke(initial_state, config=config)

    # Core Assertions
    assert "final_memo" in final_output
    assert len(final_output["final_memo"]) > 100
    assert final_output["revision_count"] <= MAX_REVISIONS
    assert len(final_output["research_snippets"]) > 0
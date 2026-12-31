import pytest
from src.nodes.strategist import strategist_node
from src.nodes.researcher import researcher_node
from src.nodes.grader import grader_node

def test_strategist_planning_phase():
    mock_state = {
        "topic": "Mercado Livre Brazilian logistics 2024",
        "search_query": "",
        "math_task": "",
        "research_snippets": [],
        "math_result": None,
        "draft_memo": "",
        "critique": None,
        "revision_count": 0,
        "final_memo": ""
    }
    output = strategist_node(mock_state)
    assert "search_query" in output
    assert len(output["search_query"]) > 5
    assert "math_task" in output

def test_researcher_node_execution():
    mock_state = {
        "topic": "Mercado Livre logistics",
        "search_query": "Mercado Livre logistics Brazil 2024",
        "math_task": "100 * 1.15",
        "research_snippets": [],
        "math_result": None,
        "draft_memo": "",
        "critique": None,
        "revision_count": 0,
        "final_memo": ""
    }
    output = researcher_node(mock_state)
    assert len(output["research_snippets"]) > 0
    assert output["math_result"] == "115.00"
    assert len(output["draft_memo"]) > 20

def test_grader_node_factual_check():
    mock_state = {
        "topic": "Mercado Livre logistics",
        "draft_memo": "Mercado Livre invested in logistics in Brazil in 2024.",
        "research_snippets": ["[Source]: Mercado Livre invested in expanding fulfillment centers in Brazil in 2024..."],
    }
    output = grader_node(mock_state)
    assert "critique" in output
from langgraph.graph import StateGraph, START, END
from src.state import AnalystState
from src.nodes.strategist import strategist_node
from src.nodes.researcher import researcher_node
from src.nodes.grader import grader_node
from src.config import MAX_REVISIONS

# ---------------------------------------------------------------------------
# Conditional Edge / Circuit Breaker Router
# ---------------------------------------------------------------------------

def route_after_grading(state: AnalystState) -> str:
    """
    The LeMons Circuit Breaker:
    - If no critique (passed): Proceed to final synthesis.
    - If critique exists BUT revision_count >= MAX_REVISIONS: Force proceed to synthesis (no infinite loops).
    - If critique exists AND revision_count < MAX_REVISIONS: Loop back for 1 targeted revision.
    """
    critique = state.get("critique")
    revision_count = state.get("revision_count", 0)

    if not critique:
        return "synthesize"
    
    if revision_count >= MAX_REVISIONS:
        return "synthesize"

    return "revise"

def revision_step(state: AnalystState) -> dict:
    """
    Helper node that increments the revision counter and clears previous snippets
    so the Strategist knows it is re-planning based on critique.
    """
    return {
        "revision_count": state.get("revision_count", 0) + 1,
        "research_snippets": [],  # Clear to trigger Strategist Phase A with critique
    }

# ---------------------------------------------------------------------------
# Graph Construction
# ---------------------------------------------------------------------------

def create_analyst_graph():
    """
    Assembles and compiles the deterministic 3-node cyclic market research graph.
    """
    workflow = StateGraph(AnalystState)

    # 1. Register Nodes
    workflow.add_node("strategist", strategist_node)
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("grader", grader_node)
    workflow.add_node("prepare_revision", revision_step)
    workflow.add_node("synthesizer", strategist_node)  # Strategist handles Phase B synthesis

    # 2. Define Deterministic Edges
    workflow.add_edge(START, "strategist")
    workflow.add_edge("strategist", "researcher")
    workflow.add_edge("researcher", "grader")

    # 3. Define Conditional Routing
    workflow.add_conditional_edges(
        "grader",
        route_after_grading,
        {
            "synthesize": "synthesizer",
            "revise": "prepare_revision",
        }
    )

    # Edge from revision step back to strategist planning
    workflow.add_edge("prepare_revision", "strategist")
    
    # Edge from synthesis to completion
    workflow.add_edge("synthesizer", END)

    # Rule #9: Compile without in-line checkpointer for server/script flexibility
    return workflow.compile()

# Public instance ready for import or LangGraph CLI
app = create_analyst_graph()
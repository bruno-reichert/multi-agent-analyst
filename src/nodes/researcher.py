from langchain_core.prompts import ChatPromptTemplate
from src.state import AnalystState
from src.config import get_grader_model
from src.tools.search import run_pruned_search
from src.tools.calculator import calculate_metric

def researcher_node(state: AnalystState) -> dict:
    """
    Researcher & Quant Node:
    1. Executes pruned web search via Tavily.
    2. Runs deterministic arithmetic in RAM via AST calculator.
    3. Drafts an initial memo using Groq (fast inference, low latency).
    """
    search_query = state.get("search_query", "")
    math_task = state.get("math_task", "")
    topic = state.get("topic", "")

    # 1. Fetch live pruned web data
    snippets = run_pruned_search(search_query) if search_query else ["No search query provided."]

    # 2. Execute deterministic math if specified
    math_result = None
    if math_task and math_task.strip():
        math_result = calculate_metric(math_task)

    # 3. Draft the initial memo with Groq
    groq_model = get_grader_model()
    
    snippets_block = "\n".join(snippets)
    math_block = f"Quant Metric: {math_result}" if math_result else "No math metric computed."

    draft_prompt = f"""
You are a Market Research Analyst. Write a preliminary draft memo based strictly on the facts below.

Topic: {topic}

External Facts:
{snippets_block}

{math_block}

Guidelines:
- Keep it under 150 words.
- Stick 100% to the provided facts. Do not invent any numbers or claims.
- Include source references where available.
"""
    response = groq_model.invoke(draft_prompt)
    draft_memo = response.content.strip()

    return {
        "research_snippets": snippets,
        "math_result": math_result,
        "draft_memo": draft_memo
    }
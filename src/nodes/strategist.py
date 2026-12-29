from pydantic import BaseModel, Field
from src.state import AnalystState
from src.config import get_strategist_model

# Structured output schema for the planning phase
class StrategyPlan(BaseModel):
    search_query: str = Field(
        description="A concise, highly specific search query to find external market data or competitor metrics."
    )
    math_task: str = Field(
        default="",
        description="An optional arithmetic expression to calculate once numbers are found, e.g. '((110 - 80) / 80) * 100'. Leave blank if none."
    )

def strategist_node(state: AnalystState) -> dict:
    """
    Strategist Node powered by Google Gemini (Large context, strong reasoning).
    - If no research exists: Plans the single best query and math task.
    - If research exists (or on revision): Synthesizes the final executive memo.
    """
    model = get_strategist_model()
    topic = state.get("topic", "")
    critique = state.get("critique")
    research_snippets = state.get("research_snippets", [])
    math_result = state.get("math_result")

    # PHASE A: Planning (No research collected yet)
    if not research_snippets:
        planner = model.with_structured_output(StrategyPlan)
        
        prompt = (
            f"You are a Senior Strategy Director conducting desk research.\n"
            f"Topic: {topic}\n"
        )
        if critique:
            prompt += f"\nPrevious attempt feedback to address: {critique}\n"
            
        prompt += (
            "\nProduce exactly ONE targeted web search query to extract the most critical facts "
            "and identify any mathematical calculation needed."
        )
        
        plan: StrategyPlan = planner.invoke(prompt)
        return {
            "search_query": plan.search_query,
            "math_task": plan.math_task
        }

    # PHASE B: Final Synthesis (Research & Math are available)
    else:
        snippets_text = "\n".join(research_snippets)
        math_text = f"Calculated Quantitative Metric: {math_result}" if math_result else "No quantitative metric computed."

        synthesis_prompt = f"""
You are a Strategy Director writing a high-impact Executive Briefing Memo.

Topic: {topic}

Verified Market Evidence:
{snippets_text}

Quantitative Analysis:
{math_text}

Instructions:
1. Write a professional, concise executive memo (max 200 words).
2. Explicitly cite the sources provided in the snippets.
3. Incorporate the quantitative calculation naturally into the business narrative.
4. Conclude with 1 clear strategic takeaway.
"""
        response = model.invoke(synthesis_prompt)
        
        # Rule #2: Safely extract list or string content from Gemini
        content = response.content
        final_text = content[0]["text"] if isinstance(content, list) else content

        return {
            "final_memo": final_text.strip()
        }
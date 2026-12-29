from typing import Optional
from pydantic import BaseModel, Field
from src.state import AnalystState
from src.config import get_grader_model

# Structured output for the editor
class GradeResult(BaseModel):
    passed: bool = Field(
        description="True if the memo is factually grounded in the snippets and answers the brief; False if hallucinated or incomplete."
    )
    critique: Optional[str] = Field(
        default=None,
        description="Concise critique explaining what is missing or inaccurate if passed is False."
    )

def grader_node(state: AnalystState) -> dict:
    """
    Grader Node powered by Groq:
    Evaluates draft_memo against research_snippets for factual accuracy and relevance.
    """
    model = get_grader_model()
    topic = state.get("topic", "")
    draft_memo = state.get("draft_memo", "")
    snippets = state.get("research_snippets", [])

    grader_evaluator = model.with_structured_output(GradeResult)

    snippets_text = "\n".join(snippets)

    prompt = f"""
You are a meticulous Editorial Director and Fact-Checker.
Evaluate the drafted market research memo strictly against the provided source evidence.

Topic Brief: {topic}

Source Evidence:
{snippets_text}

Draft Memo:
{draft_memo}

Evaluation Criteria:
1. Groundedness: Are all claims and figures present in or logically inferred from the Source Evidence?
2. Relevance: Does the memo address the Topic Brief?

If the memo passes both criteria, set passed=True.
If it contains unsupported numbers or fails the brief, set passed=False and provide a concise critique.
"""
    result: GradeResult = grader_evaluator.invoke(prompt)

    return {
        "critique": result.critique if not result.passed else None
    }
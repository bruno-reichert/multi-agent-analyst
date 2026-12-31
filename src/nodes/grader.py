from typing import Optional
from pydantic import BaseModel, Field
from langchain_core.messages import SystemMessage, HumanMessage
from src.state import AnalystState
from src.config import get_grader_model

# Structured output schema for the editor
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

    # Use method="json_mode" with explicit JSON instructions to satisfy Groq's gateway validator
    grader_evaluator = model.with_structured_output(GradeResult, method="json_mode")

    snippets_text = "\n".join(snippets)

    messages = [
        SystemMessage(
            content=(
                "You are an Editorial Director and Fact-Checker. "
                "You must output your evaluation strictly as a valid json object with keys: "
                "'passed' (boolean) and 'critique' (string or null)."
            )
        ),
        HumanMessage(
            content=f"""
Please evaluate the following drafted memo and return a json response.

Topic Brief: {topic}

Source Evidence:
{snippets_text}

Draft Memo:
{draft_memo}

Criteria:
1. Groundedness: Are claims/numbers directly supported by Source Evidence?
2. Relevance: Does the memo answer the Topic Brief?

If passes both, set passed=true and critique=null.
If fails, set passed=false and provide critique. Output must be raw json.
"""
        ),
    ]

    result: GradeResult = grader_evaluator.invoke(messages)

    return {
        "critique": result.critique if not result.passed else None
    }
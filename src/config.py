import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from tavily import TavilyClient

# Load environment variables
load_dotenv()

# ==========================================
# 🛑 Geo Metro Quota & Token Constraints
# ==========================================
MAX_SEARCH_RESULTS = 2          # Rule #5: Cap Tavily at 2 results
MAX_SNIPPET_LENGTH = 350        # Rule #5: Slice snippets to max 350 chars
MAX_REVISIONS = 1               # Hard loop ceiling: max 1 retry to kill infinite loops

# Model Slugs verified live
STRATEGIST_MODEL_NAME = "gemini-3.5-flash-lite"
GRADER_MODEL_NAME = "openai/gpt-oss-20b"


# ==========================================
# 🤖 Model Initializers (Quota Sharded)
# ==========================================

def get_strategist_model() -> ChatGoogleGenerativeAI:
    """
    Strategist Engine: Google Gemini 3.5 Flash.
    Used for query formulation and final memo synthesis.
    """
    api_key = os.getenv("GOOGLE_API_KEY", "").strip().strip('"').strip("'")
    if not api_key:
        raise ValueError("Missing GOOGLE_API_KEY in environment variables.")
    
    return ChatGoogleGenerativeAI(
        model=STRATEGIST_MODEL_NAME,
        temperature=0.2,
        google_api_key=api_key,
        max_retries=1,  # Fast failure visibility (Rule #17)
    )

def get_grader_model() -> ChatGroq:
    """
    Grader Engine: Groq openai/gpt-oss-20b.
    Fast, reliable, 30k+ TPM quota tier.
    """
    api_key = os.getenv("GROQ_API_KEY", "").strip().strip('"').strip("'")
    if not api_key:
        raise ValueError("Missing GROQ_API_KEY in environment variables.")
    
    return ChatGroq(
        model=GRADER_MODEL_NAME,
        temperature=0.0,
        api_key=api_key,
        max_retries=1,
    )

def get_tavily_client() -> TavilyClient:
    """
    Tavily search client wrapper.
    """
    api_key = os.getenv("TAVILY_API_KEY", "").strip().strip('"').strip("'")
    if not api_key:
        raise ValueError("Missing TAVILY_API_KEY in environment variables.")
    
    return TavilyClient(api_key=api_key)
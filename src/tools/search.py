from typing import List
from src.config import get_tavily_client, MAX_SEARCH_RESULTS, MAX_SNIPPET_LENGTH

def run_pruned_search(query: str) -> List[str]:
    """
    Executes Tavily search with aggressive Geo Metro constraints:
    - Max 2 results.
    - Total snippet string strictly bounded to prevent token bloat.
    """
    client = get_tavily_client()
    try:
        response = client.search(
            query=query,
            max_results=MAX_SEARCH_RESULTS,
            search_depth="basic",
            include_raw_content=False,
        )
        
        pruned_snippets: List[str] = []
        for result in response.get("results", []):
            content = result.get("content", "").strip()
            title = result.get("title", "Untitled Source").strip()
            url = result.get("url", "").strip()
            
            # Prune title and content to keep things lean
            short_title = title[:80]
            short_content = content[:MAX_SNIPPET_LENGTH]
            
            snippet_formatted = f"[{short_title}] ({url}): {short_content}..."
            
            # Absolute hard ceiling on the entire block (450 chars max)
            pruned_snippets.append(snippet_formatted[:450])
            
        return pruned_snippets
    except Exception as e:
        return [f"Search failed or offline: {str(e)}"]
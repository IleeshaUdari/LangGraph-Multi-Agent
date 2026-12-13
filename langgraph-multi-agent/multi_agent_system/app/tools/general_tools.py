import os
from datetime import datetime, timezone

from langchain_core.tools import tool
from langchain_tavily import TavilySearch


@tool
def get_current_utc_time() -> str:
    """Get the current UTC date and time."""
    return datetime.now(timezone.utc).isoformat()


@tool
def search_web(query: str) -> str:
    """Search the live web using Tavily for up-to-date information, news, and external facts."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return "Web search is unavailable: TAVILY_API_KEY not configured."
    try:
        tavily = TavilySearch(max_results=3)
        res = tavily.invoke(query)
        return str(res)
    except Exception as exc:
        return f"Web search error: {exc}"


GENERAL_TOOLS = [get_current_utc_time, search_web]

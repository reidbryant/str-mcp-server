"""calc_return MCP tool — researches short-term rental revenue estimates via Tavily."""

from typing import Any, Dict, List

from tavily import TavilyClient

from str_mcp_server.src.settings import settings
from str_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()


def calc_return(zipcode: str, property_type: str = "house") -> Dict[str, Any]:
    """Research estimated short-term rental daily rate and occupancy for a ZIP code.

    Searches Airbnb, VRBO, AirDNA, Mashvisor, and STR market data sources to
    estimate the nightly rental rate and average occupancy percentage for
    short-term rental properties in the given ZIP code.

    Args:
        zipcode: US ZIP code to research (e.g., "90210")
        property_type: Type of property — "house", "condo", or "apartment" (default: "house")

    Returns:
        Dictionary with estimated daily_rate (USD/night), occupancy_rate (0-1),
        annual_revenue estimate, and source references.
    """
    logger.info(
        "calc_return invoked",
        extra={"zipcode": zipcode, "property_type": property_type},
    )

    if not settings.TAVILY_API_KEY:
        return {
            "status": "error",
            "error": "TAVILY_API_KEY not configured",
            "message": "Web search API key is required",
        }

    try:
        client = TavilyClient(api_key=settings.TAVILY_API_KEY)

        queries = [
            f"Airbnb average nightly rate {zipcode} short term rental income 2024 2025",
            f"VRBO average daily rate occupancy {zipcode} vacation rental market",
            f"AirDNA STR market data {zipcode} revenue occupancy rate",
            f"short term rental investment {zipcode} Airbnb income monthly annual",
        ]

        all_results: List[Dict[str, Any]] = []
        seen_urls: set = set()

        for query in queries:
            try:
                response = client.search(
                    query=query,
                    search_depth="advanced",
                    max_results=5,
                    include_answer=True,
                )
                for result in response.get("results", []):
                    url = result.get("url", "")
                    if url not in seen_urls:
                        seen_urls.add(url)
                        content = result.get("content", "")
                        if len(content) > settings.WEB_SEARCH_MAX_SNIPPET_LENGTH:
                            content = content[: settings.WEB_SEARCH_MAX_SNIPPET_LENGTH] + "..."
                        all_results.append(
                            {
                                "title": result.get("title", ""),
                                "url": url,
                                "content": content,
                                "score": result.get("score", 0),
                            }
                        )
                if response.get("answer"):
                    all_results.append(
                        {
                            "title": f"Search Summary: {query[:60]}",
                            "url": "tavily-answer",
                            "content": response["answer"],
                            "score": 1.0,
                        }
                    )
            except Exception as e:
                logger.warning(f"Query failed: {query[:60]}... error={e}")

        all_results.sort(key=lambda x: x.get("score", 0), reverse=True)

        output = {
            "status": "success",
            "zipcode": zipcode,
            "property_type": property_type,
            "total_sources": len(all_results),
            "market_research": all_results[:12],
            "message": (
                f"Retrieved {len(all_results)} STR market data sources for ZIP {zipcode}. "
                "Use this data to estimate daily_rate and occupancy_rate for the synthesis."
            ),
            "instructions": (
                "Analyze the market_research results to extract or estimate: "
                "(1) average nightly/daily rate in USD, "
                "(2) average occupancy rate as a decimal (e.g., 0.65 = 65%). "
                "Then calculate: annual_revenue = daily_rate * occupancy_rate * 365."
            ),
        }

        logger.info(f"calc_return completed: {len(all_results)} sources for {zipcode}")
        return output

    except Exception as e:
        logger.exception(f"Error in calc_return: {e}")
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to research STR returns",
        }

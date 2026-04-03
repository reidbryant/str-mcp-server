"""search_zillow MCP tool — searches Zillow.com for STR properties via Tavily."""

import asyncio
from typing import Any, Dict, List

from tavily import TavilyClient

from str_mcp_server.src.settings import settings
from str_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()


def search_zillow(zipcode: str, min_price: str, max_price: str) -> Dict[str, Any]:
    """Search for real estate properties in a given ZIP code within a price range.

    Uses web search to find active listings on Zillow, Redfin, and Realtor.com
    for properties suitable for short-term rental investment.

    Args:
        zipcode: US ZIP code to search (e.g., "90210")
        min_price: Minimum listing price in USD (e.g., "200000")
        max_price: Maximum listing price in USD (e.g., "600000")

    Returns:
        Dictionary with property listings found in the area and price range.
    """
    logger.info(
        "search_zillow invoked",
        extra={"zipcode": zipcode, "min_price": min_price, "max_price": max_price},
    )

    try:
        min_p = int(float(min_price))
        max_p = int(float(max_price))
    except (ValueError, TypeError):
        return {
            "status": "error",
            "error": "min_price and max_price must be valid numbers",
            "message": "Invalid price range provided",
        }

    if not settings.TAVILY_API_KEY:
        return {
            "status": "error",
            "error": "TAVILY_API_KEY not configured",
            "message": "Web search API key is required for property search",
        }

    try:
        client = TavilyClient(api_key=settings.TAVILY_API_KEY)

        min_fmt = f"${min_p:,}"
        max_fmt = f"${max_p:,}"

        queries = [
            f"Zillow homes for sale {zipcode} price between {min_fmt} and {max_fmt}",
            f"Redfin property listings {zipcode} {min_fmt} to {max_fmt}",
            f"site:realtor.com homes {zipcode} price {min_fmt}-{max_fmt}",
        ]

        all_results: List[Dict[str, Any]] = []
        seen_urls: set = set()

        for query in queries:
            try:
                response = client.search(
                    query=query,
                    search_depth="advanced",
                    max_results=settings.WEB_SEARCH_MAX_RESULTS,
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
            except Exception as e:
                logger.warning(f"Query failed: {query[:60]}... error={e}")

        all_results.sort(key=lambda x: x.get("score", 0), reverse=True)

        output = {
            "status": "success",
            "zipcode": zipcode,
            "price_range": {"min": min_p, "max": max_p},
            "total_results": len(all_results),
            "listings": all_results[:15],
            "message": (
                f"Found {len(all_results)} property listings in ZIP {zipcode} "
                f"between {min_fmt} and {max_fmt}"
            ),
        }
        logger.info(f"search_zillow completed: {len(all_results)} results for {zipcode}")
        return output

    except Exception as e:
        logger.exception(f"Error in search_zillow: {e}")
        return {
            "status": "error",
            "error": str(e),
            "message": "Failed to search for properties",
        }

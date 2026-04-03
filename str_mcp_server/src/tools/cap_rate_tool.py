"""cap_rate MCP tool — calculates Cap Rate for STR properties."""

from typing import Any, Dict, List, Optional

from str_mcp_server.utils.pylogger import get_python_logger

logger = get_python_logger()

# Typical STR expense ratios as a fraction of gross revenue
STR_EXPENSE_RATIO = 0.40  # 40% of gross revenue for expenses (cleaning, platform fees, mgmt, utilities, insurance, maintenance)


def cap_rate(
    properties: str,
    daily_rate: str,
    occupancy_rate: str,
    annual_expenses_override: Optional[str] = None,
) -> Dict[str, Any]:
    """Calculate Cap Rate (NOI / Purchase Price) for one or more STR properties.

    Cap Rate = Net Operating Income (NOI) / Purchase Price
    NOI = Gross Annual Revenue - Annual Operating Expenses
    Gross Annual Revenue = daily_rate * occupancy_rate * 365

    Args:
        properties: JSON string or comma-separated list of "address:price" pairs.
                    Example: "123 Main St:350000,456 Oak Ave:425000"
                    Or a single property: "123 Main St:350000"
        daily_rate: Estimated nightly rental rate in USD (e.g., "150")
        occupancy_rate: Estimated occupancy rate as decimal (e.g., "0.65" for 65%)
        annual_expenses_override: Optional total annual operating expenses in USD.
                                  If not provided, uses 40% of gross revenue.

    Returns:
        Dictionary with cap rate calculation for each property.
    """
    logger.info(
        "cap_rate invoked",
        extra={
            "properties": str(properties)[:200],
            "daily_rate": daily_rate,
            "occupancy_rate": occupancy_rate,
        },
    )

    try:
        daily = float(daily_rate)
        occupancy = float(occupancy_rate)
    except (ValueError, TypeError):
        return {
            "status": "error",
            "error": "daily_rate and occupancy_rate must be valid numbers",
            "message": "Invalid input values",
        }

    if not (0 < occupancy <= 1.0):
        return {
            "status": "error",
            "error": f"occupancy_rate must be between 0 and 1, got {occupancy}",
            "message": "Invalid occupancy rate",
        }

    if daily <= 0:
        return {
            "status": "error",
            "error": f"daily_rate must be positive, got {daily}",
            "message": "Invalid daily rate",
        }

    # Parse properties
    parsed: List[Dict[str, Any]] = []
    try:
        import json as _json

        raw = properties.strip()
        if raw.startswith("[") or raw.startswith("{"):
            data = _json.loads(raw)
            if isinstance(data, list):
                for item in data:
                    if isinstance(item, dict):
                        parsed.append(
                            {
                                "address": str(item.get("address", item.get("name", "Property"))),
                                "purchase_price": float(item.get("price", item.get("purchase_price", 0))),
                            }
                        )
            elif isinstance(data, dict):
                parsed.append(
                    {
                        "address": str(data.get("address", "Property")),
                        "purchase_price": float(data.get("price", data.get("purchase_price", 0))),
                    }
                )
        else:
            for part in raw.split(","):
                part = part.strip()
                if not part:
                    continue
                if ":" in part:
                    addr, price = part.rsplit(":", 1)
                    parsed.append(
                        {
                            "address": addr.strip(),
                            "purchase_price": float(price.strip().replace("$", "").replace(",", "")),
                        }
                    )
                else:
                    try:
                        price_only = float(part.replace("$", "").replace(",", ""))
                        parsed.append({"address": "Property", "purchase_price": price_only})
                    except ValueError:
                        pass
    except Exception as e:
        return {
            "status": "error",
            "error": f"Could not parse properties: {e}",
            "message": "Invalid properties format. Use 'address:price,address:price' or JSON.",
        }

    if not parsed:
        return {
            "status": "error",
            "error": "No valid properties parsed",
            "message": "Provide properties as 'address:price' pairs separated by commas",
        }

    # Gross annual revenue
    gross_annual_revenue = daily * occupancy * 365

    # Annual expenses
    if annual_expenses_override:
        try:
            annual_expenses = float(
                str(annual_expenses_override).replace("$", "").replace(",", "")
            )
        except (ValueError, TypeError):
            annual_expenses = gross_annual_revenue * STR_EXPENSE_RATIO
    else:
        annual_expenses = gross_annual_revenue * STR_EXPENSE_RATIO

    noi = gross_annual_revenue - annual_expenses

    results: List[Dict[str, Any]] = []
    for prop in parsed:
        price = prop["purchase_price"]
        if price <= 0:
            results.append(
                {
                    "address": prop["address"],
                    "purchase_price": price,
                    "error": "Purchase price must be positive",
                    "cap_rate": None,
                }
            )
            continue

        cap = (noi / price) * 100
        rating = (
            "Excellent (>8%)" if cap >= 8
            else "Good (6-8%)" if cap >= 6
            else "Fair (4-6%)" if cap >= 4
            else "Poor (<4%)"
        )

        results.append(
            {
                "address": prop["address"],
                "purchase_price": price,
                "purchase_price_formatted": f"${price:,.0f}",
                "gross_annual_revenue": round(gross_annual_revenue, 2),
                "gross_annual_revenue_formatted": f"${gross_annual_revenue:,.0f}",
                "annual_expenses": round(annual_expenses, 2),
                "annual_expenses_formatted": f"${annual_expenses:,.0f}",
                "noi": round(noi, 2),
                "noi_formatted": f"${noi:,.0f}",
                "cap_rate_percent": round(cap, 2),
                "cap_rate_formatted": f"{cap:.2f}%",
                "rating": rating,
            }
        )

    output = {
        "status": "success",
        "inputs": {
            "daily_rate": daily,
            "daily_rate_formatted": f"${daily:,.0f}/night",
            "occupancy_rate": occupancy,
            "occupancy_rate_formatted": f"{occupancy * 100:.1f}%",
            "expense_ratio": (
                f"{(annual_expenses / gross_annual_revenue * 100):.1f}%"
                if gross_annual_revenue > 0 else "N/A"
            ),
        },
        "shared_financials": {
            "gross_annual_revenue": round(gross_annual_revenue, 2),
            "annual_expenses": round(annual_expenses, 2),
            "noi": round(noi, 2),
        },
        "properties": results,
        "total_properties": len(results),
        "message": f"Cap rate calculated for {len(results)} properties. NOI = ${noi:,.0f}/year.",
        "methodology": (
            "Cap Rate = NOI / Purchase Price. "
            f"NOI = Gross Revenue - Expenses. "
            f"Gross Revenue = ${daily}/night × {occupancy*100:.0f}% occupancy × 365 nights. "
            f"Expenses estimated at {STR_EXPENSE_RATIO*100:.0f}% of gross revenue "
            "(cleaning fees, platform fees, property mgmt, utilities, insurance, maintenance)."
        ),
    }

    logger.info(f"cap_rate completed for {len(results)} properties")
    return output

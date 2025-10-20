def compute_line_totals(items):
    results = []
    for item in items:
        price_with_margin = item.unit_cost * (1 + item.margin_pct / 100)

        # ✅ Round total to 2 decimals (important for currency)
        line_total = round(price_with_margin * item.qty, 2)

        results.append({
            "sku": item.sku,
            "qty": item.qty,
            "unit_cost": item.unit_cost,
            "margin_pct": item.margin_pct,
            "line_total": line_total
        })
    return results


def format_currency(amount, currency="SAR"):
    """Formats a number into a readable currency string."""
    return f"{amount:,.2f} {currency}"

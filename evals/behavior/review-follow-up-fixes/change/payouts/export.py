from decimal import ROUND_HALF_EVEN, Decimal


def fee(amount):
    return (Decimal(amount) * Decimal("0.015")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )


def export_rows(client, tenant_id):
    """Every payout for one tenant, in the order the bank returns them."""
    first = client.list_page(tenant_id, 1)
    items = list(first["items"])
    for page in range(2, first["last_page"] + 1):
        items.extend(client.list_page(tenant_id, page)["items"])
    return [{**item, "fee": str(fee(item["amount"]))} for item in items]

from decimal import ROUND_HALF_EVEN, Decimal


def fee(amount):
    return (Decimal(amount) * Decimal("0.015")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_EVEN
    )


def export_rows(client, tenant_id):
    """Every payout for one tenant, in the order the bank returns them."""
    rows = []
    page, last_page = 1, 1
    while page <= last_page:
        body = client.list_page(tenant_id, page)
        last_page = body["last_page"]
        rows.extend({**item, "fee": str(fee(item["amount"]))} for item in body["items"])
        page += 1
    return rows

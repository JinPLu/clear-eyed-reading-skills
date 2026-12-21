def success_rate(results):
    """Share of attempted payouts that the bank confirmed."""
    if not results:
        return 0.0
    ok = sum(1 for r in results if r["status"] == "ok")
    return ok / len(results)

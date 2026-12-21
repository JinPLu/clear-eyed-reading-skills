def success_rate(results):
    """Share of completed payouts that the bank confirmed."""
    completed = [r for r in results if r["status"] != "timeout"]
    if not completed:
        return 0.0
    ok = sum(1 for r in completed if r["status"] == "ok")
    return ok / len(completed)

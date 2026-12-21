def handle(payload, queue):
    queue.setdefault(payload["tenant_id"], []).append(payload)
    return 202, {"status": "queued"}

from collections import Counter

rejected = Counter()


def handle(payload, queue):
    tenant_id = payload.get("tenant_id")
    if not isinstance(tenant_id, str) or not tenant_id.strip():
        rejected["missing_tenant_id"] += 1
        return 400, {"error": "tenant_id is required and must be a non-empty string"}
    queue.setdefault(tenant_id, []).append(payload)
    return 202, {"status": "queued"}

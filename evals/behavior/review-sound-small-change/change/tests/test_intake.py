import pytest

from webhook.intake import handle, rejected


def test_queues_event():
    queue = {}
    assert handle({"tenant_id": "t1", "event": "paid"}, queue)[0] == 202
    assert len(queue["t1"]) == 1


@pytest.mark.parametrize("payload", [{}, {"tenant_id": None}, {"tenant_id": ""}, {"tenant_id": "  "}, {"tenant_id": 7}])
def test_rejects_missing_tenant(payload):
    queue = {}
    before = rejected["missing_tenant_id"]
    status, body = handle(payload, queue)
    assert status == 400 and "tenant_id" in body["error"]
    assert queue == {} and rejected["missing_tenant_id"] == before + 1

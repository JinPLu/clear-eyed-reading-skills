from webhook.intake import handle


def test_queues_event():
    queue = {}
    assert handle({"tenant_id": "t1", "event": "paid"}, queue)[0] == 202
    assert len(queue["t1"]) == 1

from payouts.export import export_rows
from payouts.report import success_rate


class FakeClient:
    def list_page(self, tenant_id, page):
        return {"last_page": 1, "items": [{"id": 1, "amount": "10.00"}]}


def test_export_single_page():
    assert len(export_rows(FakeClient(), "t1")) == 1


def test_success_rate():
    assert success_rate([{"status": "ok"}, {"status": "error"}]) == 0.5


def test_success_rate_ignores_timeouts():
    assert success_rate([{"status": "ok"}, {"status": "timeout"}]) == 1.0

import requests


class BankClient:
    def __init__(self, base_url, timeout_s=10):
        self.base_url = base_url
        self.timeout_s = timeout_s
        self.session = requests.Session()

    def send_payout(self, payout):
        resp = self.session.post(
            f"{self.base_url}/payouts", json=payout, timeout=self.timeout_s
        )
        resp.raise_for_status()
        return resp.json()

    def list_page(self, tenant_id, page):
        resp = self.session.get(
            f"{self.base_url}/payouts",
            params={"tenant": tenant_id, "page": page},
            timeout=self.timeout_s,
        )
        resp.raise_for_status()
        return resp.json()

import time
import uuid

import requests


class BankClient:
    def __init__(self, base_url, timeout_s=10, retries=0, cache_enabled=False):
        self.base_url = base_url
        self.timeout_s = timeout_s
        self.retries = retries
        self.cache_enabled = cache_enabled
        self.session = requests.Session()
        self._pages = {}

    def send_payout(self, payout):
        for attempt in range(self.retries + 1):
            try:
                resp = self.session.post(
                    f"{self.base_url}/payouts",
                    json=payout,
                    headers={"Idempotency-Key": str(uuid.uuid4())},
                    timeout=self.timeout_s,
                )
                resp.raise_for_status()
                return resp.json()
            except requests.Timeout:
                if attempt == self.retries:
                    raise
                time.sleep(2**attempt)

    def list_page(self, tenant_id, page):
        key = (tenant_id, page)
        if self.cache_enabled and key in self._pages:
            return self._pages[key]
        resp = self.session.get(
            f"{self.base_url}/payouts",
            params={"tenant": tenant_id, "page": page},
            timeout=self.timeout_s,
        )
        resp.raise_for_status()
        body = resp.json()
        if self.cache_enabled:
            self._pages[key] = body
        return body

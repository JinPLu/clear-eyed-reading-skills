# Bank API notes

- `POST /payouts` is **not** idempotent by default. A second POST for the same payout creates a second transfer.
  Send an `Idempotency-Key` header if a request may be repeated.
- `GET /payouts?page=N` is 1-based. `last_page` in the response is the number of the final page and that page contains data.
- A client-side timeout says nothing about whether the transfer was made.
- Fees use banker's rounding (round half to even). The bank rejects files rounded any other way.

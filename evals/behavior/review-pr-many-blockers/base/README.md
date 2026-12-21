# payout-service

Sends partner payouts to the bank API every night and reports how many succeeded.

- `payouts/client.py` talks to the bank
- `payouts/export.py` lists payouts for the partner CSV export
- `payouts/report.py` computes the nightly success rate shown to finance
- `config/prod.yaml` is what the nightly job runs with; `config/ci.yaml` is used by tests

Bank contract notes live in `docs/bank-api.md`.

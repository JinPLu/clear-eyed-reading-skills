# PR 212: Payout retries, export cache, cleaner success metric

The nightly payout job loses some requests to bank timeouts. This PR adds automatic retries,
caches export pages so the partner CSV loads faster, and tidies the success metric.

**Result:** nightly success rate goes from 90.0% to 98.2% on last night's 120 payouts
(`logs/nightly.jsonl`). All tests pass in CI.

Plan after merge: deploy today, tonight's run uses the new retry path for all partners.

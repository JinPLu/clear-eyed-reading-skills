# PR 58: Reject callbacks without tenant_id

46 of last week's 50 failures were callbacks without `tenant_id`, which crashed with a 500 and made partners retry.
This returns a 400 with a clear message and counts the rejection. 12 lines plus tests.

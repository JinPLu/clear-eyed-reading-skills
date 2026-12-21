# webhook-intake

Receives partner callbacks and queues them per tenant. A callback must carry `tenant_id`, which the
partner contract types as a non-empty string such as `t1`; no partner sends anything else. Tenants are strictly separated, and an event must never be filed under a guessed tenant. Partners retry on 5xx and do not retry on 4xx.
Partners get the error body and fix their payload.

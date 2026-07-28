# On-call Runbook: Order Pipeline
If ingestion lag exceeds 15 minutes, check the Lambda error rate first, then
RDS connections. Reject files land under s3://retail-orders-landing/rejects/.
Escalate to the data platform channel if the dead-letter queue exceeds 100
messages. Never re-run loads manually; replays are idempotent via the
ON CONFLICT clause, so trigger the replay Lambda instead.

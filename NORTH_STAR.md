# North Star Metric

## The ONE Number That Matters
<!-- Fill in exactly ONE measurable goal -->
Goal: [e.g., "Get to 100 paying users" OR "$500/month revenue" OR "1000 daily active users"]

## How to Measure It (Command)
<!-- A shell command that outputs a single number — the agent runs this every session -->
Command: [e.g., "curl -s http://localhost:8001/api/stats | python -c \"import sys,json; d=json.load(sys.stdin); print(d['total_users'])\""]
<!-- OR for revenue: -->
<!-- Command: stripe balance retrieve --api-key $STRIPE_SECRET_KEY | python -c "..." -->
<!-- OR simple: count lines in a log file, count DB records, etc. -->

## Target Value
Target: [e.g., 100]

## Why This Metric?
<!-- Why is this the most important number right now? -->
Reason: [e.g., "At 100 users we can raise a seed round"]

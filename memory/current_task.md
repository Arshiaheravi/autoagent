# Current Task: #106 — Cerebro AI decision log + analytics page at /cerebro-analytics
Steps: 6 total | 6 remaining
- [ ] Write failing tests for GET /api/intel/cerebro-analytics and /cerebro-analytics page
- [ ] Create analytics service: aggregate AI decision counts from existing tables
- [ ] Create Pydantic response model and API route
- [ ] Create cerebro-analytics.html with chart containers, stats strip
- [ ] Create cerebro-analytics.js with fetch + Chart.js rendering
- [ ] Register route in app.py, run tests, fix failures, commit

API: GET /api/intel/cerebro-analytics
Response: CerebroAnalyticsOut — total_decisions, decisions_by_type (recommendations, anomalies, yield_predictions, treatments_scored), accuracy_metrics, decisions_per_day trend data
Sources: TreatmentRecord, HealthScore, NDVIResult, ThermalResult counts as proxy for AI activity

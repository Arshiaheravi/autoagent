# No current task

## Spec
Endpoint: GET /api/farms/{farm_id}/fields/{field_id}/disease-risk-assessment
Response: {risk_level: low|medium|high, risk_score: 0-100, at_risk_diseases: [{name_es, probability, preventive_action}], assessment_date}
Risk factors:
  - humidity > 70% → +20
  - NDVI drop > 20% month-over-month → +25
  - soil pH < 5.5 → +15
  - temperature > 35°C → +10
Default: low risk when no weather data
404 on unknown farm/field

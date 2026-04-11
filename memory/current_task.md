# Current Task: IDLE

Last completed: #166 Stress composite index — committed 798af1e (8 tests)
Next: Pick #165 (harvest recording) from backlog

## Spec
- GET /api/farms/{farm_id}/fields/{field_id}/stress-index
- Compose water_stress (40%) + disease_risk (35%) + thermal_stress (25%), each normalized 0-100
- stress_level: none (<20), low (20-39), moderate (40-59), high (60-79), critical (≥80)
- Returns: {field_id, stress_index, stress_level, components: {water, disease, thermal}, recommendation_es}
- Missing data → neutral 50 for that component
- 404 unknown farm/field

## Component sources (existing services)
- water: compute_water_stress(farm, field, db) → urgency_level: none=0, low=25, moderate=50, severe=100
- disease: compute_disease_risk_assessment(field, db) → risk_score (0-100)
- thermal: ThermalStress ORM record latest stress_index (0-1 → *100)

## ARCH DECISION
- Import compute_water_stress + compute_disease_risk_assessment (existing services)
- ThermalStress is an ORM model — query latest for the field
- Missing signals → default 50 (neutral) so stressed fields still show partial data

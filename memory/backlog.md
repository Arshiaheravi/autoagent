# Backlog — Ordered by Impact

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- Each task has explicit test cases — write exactly these tests before coding
- One task per session, no scope creep

---

### 1. Weather service — fetch and store OpenWeather forecast for a farm's coordinates
- Test: `test_fetch_weather_returns_temp_humidity_wind` — mock HTTP, assert response has temp_c, humidity_pct, wind_kmh, description, forecast_3day list
- Test: `test_fetch_weather_missing_api_key_raises` — no OPENWEATHER_API_KEY in config → raises clear error
- Test: `test_weather_record_crud` — POST /api/farms/{id}/weather stores a WeatherRecord, GET returns it
- Test: `test_weather_record_links_to_farm` — WeatherRecord.farm_id FK works, 404 if farm not found
- Files: `services/weather_client.py` (pure HTTP fetch + parse), `models/weather.py`, `api/weather.py`, `db/models.py` (WeatherRecord ORM)

### 2. Treatment recommendation engine — given health score + soil + crop type, suggest organic treatment
- Test: `test_low_ndvi_high_ph_recommends_sulfur_amendment` — health score < 40, soil pH > 8.0 → recommendation includes "acidificar suelo"
- Test: `test_healthy_field_returns_no_treatment` — health score > 80 → recommendation is "Sin tratamiento necesario"
- Test: `test_treatment_format_matches_protocol` — output has keys: problema, causa_probable, tratamiento, costo_estimado_mxn, urgencia, prevencion
- Test: `test_treatment_never_recommends_synthetic` — all recommendations in result have `organic: true`
- Test: `test_treatment_api_crud` — POST /api/farms/{id}/fields/{id}/treatments returns treatment, GET lists them
- Files: `services/intelligence/recommendations.py` (pure logic), `models/treatment.py`, `api/treatments.py`

### 3. DELETE endpoints for farms, fields, soil, and NDVI results
- Test: `test_delete_farm_cascades_fields` — DELETE /api/farms/{id} → farm gone, its fields gone
- Test: `test_delete_field_cascades_soil_and_ndvi` — DELETE field → soil analyses and NDVI results gone
- Test: `test_delete_nonexistent_returns_404` — DELETE /api/farms/999 → 404
- Test: `test_delete_soil_single` — DELETE /api/farms/{id}/fields/{id}/soil/{id} → just that record gone
- Files: add DELETE handlers to existing `api/farms.py`, `api/soil.py`, `api/ndvi.py`

### 4. Thermal stress detection — pure function from thermal array to stress map
- Test: `test_compute_thermal_stress_identifies_hot_zones` — array with values > 35°C → stress_pct > 50%
- Test: `test_compute_thermal_stress_uniform_temp_no_stress` — array of 25°C → stress_pct == 0
- Test: `test_thermal_variation_flag` — max - min > 5°C → `irrigation_deficit: true`
- Test: `test_thermal_api_stores_result` — POST /api/farms/{id}/fields/{id}/thermal with array → stores ThermalResult
- Files: `services/crop/thermal.py` (pure), `models/thermal.py`, `api/thermal.py`

### 5. Dashboard API — single endpoint that aggregates all data for a farm
- Test: `test_dashboard_returns_all_fields_with_latest_scores` — GET /api/farms/{id}/dashboard → fields with latest health_score, latest_ndvi, latest_soil
- Test: `test_dashboard_empty_farm_returns_empty_fields` — new farm with no data → fields: [], overall_health: null
- Test: `test_dashboard_ranks_fields_by_urgency` — field with score 30 appears before field with score 80
- Test: `test_dashboard_includes_weather` — if weather exists, dashboard has `weather` key
- Files: `api/dashboard.py`, `models/dashboard.py`

### 6. Natural fertilizer knowledge base — queryable collection of organic methods
- Test: `test_list_fertilizers_returns_all` — GET /api/knowledge/fertilizers → list includes compost, manure, vermicompost, biochar, aquaculture
- Test: `test_filter_by_crop_type` — GET /api/knowledge/fertilizers?crop=maiz → only methods suitable for corn
- Test: `test_fertilizer_has_required_fields` — each entry has: name, description_es, application_method, cost_per_ha_mxn, nutrient_profile
- Test: `test_seed_data_loads` — on first startup, DB has at least 8 fertilizer methods pre-loaded
- Files: `services/intelligence/fertilizers.py`, `models/fertilizer.py`, `api/knowledge.py`, seed data in `db/seeds.py`

### 7. WhatsApp chatbot MVP — receive message webhook, parse, reply (Seb action: needs WhatsApp Business API token)

### 8. Voice-to-insight pipeline — transcribe audio to structured observation (blocked on WhatsApp)

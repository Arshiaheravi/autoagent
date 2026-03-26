# Activity Log

## 2026-03-26 — FEATURE
DONE: Added Farm and Field CRUD API endpoints — POST/GET/PUT for farms and nested fields with Pydantic validation, 21 new tests.
IMPACT: Farmers and admin can now create, view, and update farms and fields via the API — foundational for all subsequent features (drone flights, health scores, WhatsApp alerts).
FILES: src/cultivos/models/farm.py, src/cultivos/api/farms.py, src/cultivos/app.py, tests/test_farms.py

## 2026-03-26 14:00 — FEATURE
DONE: Added Soil Analysis data model and CRUD API — captures pH, organic matter, NPK, texture, moisture, electrical conductivity per field with full validation.
IMPACT: Farmers and agronomists can now record and track soil composition over time — essential input for treatment recommendations and health scoring.
FILES: src/cultivos/db/models.py, src/cultivos/models/soil.py, src/cultivos/api/soil.py, src/cultivos/app.py, tests/test_soil.py

## 2026-03-26 15:30 — FEATURE
DONE: Added NDVI processing service — pure computation from NIR and Red drone bands, 5-zone health classification, field statistics API with POST/GET endpoints.
IMPACT: First functional data pipeline — drone multispectral images can now be processed into actionable crop health data (NDVI mean, stress percentage, zone breakdown).
FILES: src/cultivos/services/crop/ndvi.py, src/cultivos/models/ndvi.py, src/cultivos/api/ndvi.py, src/cultivos/db/models.py, src/cultivos/app.py, tests/test_ndvi.py

## 2026-03-26 17:30 — FEATURE
DONE: Added health scoring engine — combines NDVI stats and soil analysis into a 0-100 composite field health score with trend detection (improving/stable/declining).
IMPACT: First multi-source intelligence endpoint — farmers can now get a single actionable score for their field health, even with partial data (NDVI-only or soil-only).
FILES: src/cultivos/services/crop/health.py, src/cultivos/models/health.py, src/cultivos/api/health.py, src/cultivos/db/models.py, src/cultivos/app.py, tests/test_health.py

## 2026-03-26 — META SESSION
IMPROVED: Created missing project_root.md and tech_debt.md. Added "WHEN COMPOSING EXISTING SERVICES" section to PROMPT.md. Added graceful degradation rules to crop-analysis.md for partial inputs. Refined backlog — added dashboard integration task, clarified health scoring starts with partial data, promoted weather integration.
PATTERNS FOUND: No failures in 3 sessions (clean start). Identified upcoming risk: health scoring will be the first multi-service composition — needed guidance for partial inputs and service reuse.
PREDICTED IMPACT: Health scoring session should handle missing thermal/weather data cleanly instead of blocking. Dashboard task ensures API data reaches farmers sooner.

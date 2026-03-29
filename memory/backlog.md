# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 95. Regenerative scorecard page at /regenerativo
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/regenerative-score
- Farm/field selector → score gauge (0-100) + breakdown cards (organic %, soil carbon, treatment history, ancestral methods)
- Tests: page loads, score renders, breakdown cards show, empty state for no data
- WHY: FODECIJAL's regenerative narrative in one visual — proves platform drives sustainable agriculture outcomes

### 96. Soil carbon sequestration report at /carbono
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/carbon + /api/farms/{farm_id}/carbon
- Farm/field selector → carbon trends chart + CO2e equivalent + stats strip + per-field breakdown
- Tests: page loads, chart renders, stats update, farm-level aggregate shows, empty state
- WHY: Carbon MRV at zero marginal cost differentiates cultivOS from $10-50K competitors — ESG appeal for FODECIJAL

### 97. Anomaly detection center at /anomalias
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/anomalies
- Farm/field selector → anomaly timeline cards (health drops >15pt, NDVI >20%, thermal spikes) + severity badges
- Tests: page loads, anomaly cards render, severity color coding, empty state for no anomalies
- WHY: Proactive AI catching problems before farmers notice — proves Cerebro intelligence value

### 98. Microbiome health page at /microbioma
- API exists: data within intelligence endpoint + microbiome analysis service
- Farm/field selector → fungi/bacteria ratios, microbial diversity index, treatment impact on microbiome
- Tests: page loads, ratios render, diversity index shows, empty state
- WHY: Soil microbiome is cutting-edge regenerative agriculture indicator — differentiates cultivOS from satellite-only competitors

### 92. Crop rotation planner page at /rotacion
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/rotation
- Field selector → visual rotation calendar showing suggested crops per season with soil benefit notes
- Tests: page loads, rotation plan renders, season cards show crop + benefit, empty state for no data
- WHY: Regenerative agriculture showcase — rotation is core to soil health, directly supports FODECIJAL regenerative narrative

### 93. Drone mission planner page at /mision
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/mission-plan
- Farm/field selector → mission type dropdown → generate button → waypoint list, coverage area, estimated flight time
- Tests: page loads, mission form renders, generate triggers API call, results display waypoints
- WHY: Automated flight planning proves AI-driven drone operations — key FODECIJAL hardware+intelligence differentiator

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
- Reference architecture: Farmer.Chat (830K users, $0.35/farmer) — see knowledge.md "WhatsApp Reference Architecture"
- Pattern: Whisper ASR → translate to English → Claude API RAG → translate to Spanish → TTS
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

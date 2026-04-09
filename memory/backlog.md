# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 111. Crop photo analysis endpoint (infrastructure)
- NEW endpoint: POST /api/farms/{id}/fields/{id}/photos — accept crop photo upload, store metadata, return placeholder analysis (color histogram, basic classification)
- ORM: FieldPhoto (field_id, filename, uploaded_at, analysis_json)
- Tests: upload works, metadata stored, analysis returns, invalid image rejected
- WHY: Shows FODECIJAL the platform is ready for computer vision — even without full ML, the infrastructure and data pipeline are built.

### 113. Weather alert integration — severe weather warnings
- NEW endpoint: GET /api/farms/{id}/weather-alerts — check forecast for frost, hail, extreme heat, heavy rain thresholds → generate warnings with protective action recommendations
- Frontend section on existing /clima page showing active warnings
- Tests: threshold detection, alert generation, page renders warnings
- WHY: Immediate practical value — farmers protect crops from weather damage with timely AI warnings.

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

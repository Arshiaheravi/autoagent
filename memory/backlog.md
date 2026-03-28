# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 1. Frontend: Cerebro intelligence summary card on field detail
- When viewing a field, show a "Resumen Cerebro" card calling GET /api/farms/{id}/fields/{id}/intelligence
- Display: health score (big number + trend arrow), NDVI status badge, soil pH + organic matter, weather summary, growth stage, disease risk level, active treatment count
- Collapsible sections for detail — overview visible at a glance
- Test cases: intelligence section renders, all subsections present, handles null/missing data gracefully

### 2. Frontend: farm overview map with field health heatmap
- Use the GET /api/farms/{id}/heatmap endpoint to render field locations on a simple SVG/canvas map
- Color-code each field polygon by health score (green >75, yellow 50-75, red <50)
- Click field to navigate to field detail page (/campo?farm_id=X&field_id=Y)
- Test cases: heatmap container renders, fields colored by health, click navigates to field detail

### 3. Frontend: notification panel on dashboard
- Add a "Notificaciones" sidebar/section to the main dashboard
- Fetch GET /api/farms/{id}/notifications and render as a scrollable list
- Color-code by severity (alta=red, media=yellow, baja=green), click to acknowledge
- Test cases: notification list renders, severity colors correct, acknowledge updates state

### 4. Frontend: regenerative score card on field detail
- Show "Puntuación Regenerativa" card calling GET /api/farms/{id}/fields/{id}/regenerative-score
- Display: overall score (big number, color-coded), 5 component bars (organic treatments, ancestral methods, soil trend, microbiome, diversity), Spanish recommendations list
- Test cases: score renders, component bars present, recommendations list renders

### 5. Frontend: seasonal comparison chart on field detail
- Show "Comparación Estacional" card calling GET /api/farms/{id}/fields/{id}/seasonal-comparison
- Display: side-by-side bars for temporal vs secas (avg health, avg NDVI, treatment count)
- Use Chart.js or inline SVG for the comparison visualization
- Test cases: chart container renders, both seasons shown, handles missing season data

### 6. API documentation auto-generation
- Add OpenAPI metadata to all route files (tags, descriptions, response models)
- Ensure GET /docs renders a clean Swagger UI grouped by domain (farms, fields, intelligence, knowledge)
- No new endpoints — just enrich existing route decorators with summary/description/response_model
- FODECIJAL reviewers can browse API capabilities interactively
- Test cases: /docs returns 200, each route has a description, response models match Pydantic schemas

### 7. FODECIJAL demo walkthrough page
- Create a /demo route that guides reviewers through Cerebro's capabilities step by step
- Sections: "Datos del Campo" → "Análisis de Salud" → "Recomendaciones" → "Impacto Regenerativo"
- Each section links to the real farm/field pages with demo data pre-loaded (uses seed_demo.py farms)
- Auto-advance or click-through navigation with progress indicator
- Test cases: demo page renders, sections link to valid routes, navigation works

### 8. Frontend: treatment effectiveness dashboard
- Show ranked list of treatments from GET /api/intel/treatment-effectiveness-report
- Display: treatment name, composite score bar, success rate %, health delta, cost/ha
- Filter by crop type dropdown
- Test cases: treatment list renders, scores displayed, filter changes results

---

### BLOCKED
### 9. WhatsApp chatbot MVP (needs WhatsApp Business API token)
- Reference architecture: Farmer.Chat (830K users, $0.35/farmer) — see knowledge.md "WhatsApp Reference Architecture"
- Pattern: Whisper ASR → translate to English → Claude API RAG → translate to Spanish → TTS
- Progressive onboarding: Start → Category → Crop Selection → voice/text query
- Follow-up suggestions increase engagement 45%
- Use cultivOS knowledge bases (fertilizers, ancestral, crops) as RAG source
### 10. Voice-to-insight pipeline (blocked on WhatsApp)

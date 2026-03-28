# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 55. Farm creation + demo data seeding from UI
- API exists: POST /api/demo/seed (or needs creation)
- Add "Cargar datos de ejemplo" button for new farms — seeds sample fields, health scores, soil data, treatments
- Tests: seed creates expected records, button triggers seeding
- WHY: Grant reviewers need to see a populated dashboard instantly — no manual data entry for demos

### 56. Field boundary drawing on map
- Field detail shows field info but no map visualization
- Add a simple map view showing field boundaries (if coordinates exist) using Leaflet or similar lightweight lib
- Tests: map container renders, handles fields without coordinates gracefully
- WHY: Spatial intelligence is core to precision agriculture — FODECIJAL expects geo-aware field visualization

### 57. Portfolio PDF download button on dashboard
- API exists: POST /api/reports/portfolio
- Add "Descargar Reporte de Portafolio" button on dashboard (visible when any farm loaded)
- Downloads multi-farm PDF with health table, carbon aggregate, economic impact
- Tests: button renders, POST triggers download, handles empty farm list
- WHY: Grant reviewers get a single PDF proving cross-farm intelligence — essential for FODECIJAL "scalable platform" narrative

### 61. Drone flight log page
- API exists: GET /api/farms/{id}/fields/{id}/flights (list + stats)
- Create flights.html showing all flight logs across fields — sortable table with date, field, drone type, duration, area covered + summary stats (total flights, total hectares, hours flown)
- Tests: page renders, flight list displays, stats compute correctly, empty state handled
- WHY: FODECIJAL drone-as-a-service narrative needs visible flight operations — reviewers see the platform manages drone missions, not just imagery

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
- Reference architecture: Farmer.Chat (830K users, $0.35/farmer) — see knowledge.md "WhatsApp Reference Architecture"
- Additional reference: Krushak AgriChat Bot (github.com/astronova001/Krushak-Agri-Chat-Bot) — Django + Gemini + WhatsApp with voice + multi-language via LLM prompting (no separate NLP pipeline needed)
- Pattern: Whisper ASR → translate to English → Claude API RAG → translate to Spanish → TTS
- Progressive onboarding: Start → Category → Crop Selection → voice/text query
- Follow-up suggestions increase engagement 45%
- Use cultivOS knowledge bases (fertilizers, ancestral, crops) as RAG source
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

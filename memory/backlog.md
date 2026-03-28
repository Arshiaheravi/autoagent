# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 1. Economic impact calculator on intel page
- Backend exists: GET /api/intel/economics
- Add a card to intel.html showing per-farm economic impact: savings, ROI, water saved
- Use the same fetchJSON pattern as treatment effectiveness
- Tests: card renders with mock data, handles empty state, shows correct currency (MXN)
- WHY: FODECIJAL reviewers need to see ROI numbers — $414K MXN/farm/year is the headline stat

### 2. Carbon sequestration dashboard on intel page
- Backend exists: GET /api/farms/{id}/fields/{id}/carbon
- Add a card to intel.html showing aggregate carbon metrics across fields
- Show total estimated sequestration, per-field breakdown, trend
- Tests: card renders, handles missing data, shows correct units (tonnes CO2e)
- WHY: Environmental impact is a core FODECIJAL evaluation criterion

### 3. Farm comparison UI on intel page
- Backend exists: GET /api/intel/compare?farm_ids=1,2,3
- Add a section to intel.html with multi-select farm picker and side-by-side comparison table
- Show health scores, yield predictions, treatment counts per farm
- Tests: comparison renders with 2+ farms, handles single farm, handles empty
- WHY: Cross-farm analytics shows Cerebro works at portfolio scale, not just individual fields

### 4. PDF report download button on field detail page
- Backend exists: POST /api/farms/{id}/fields/{id}/reports/report
- Add "Descargar Reporte" button to field.html that triggers PDF generation and download
- Tests: button exists, click triggers fetch, handles error state
- WHY: FODECIJAL reviewers will want to download and share field reports — exportable docs are expected for grant evaluation

### 5. TEK validation visualization on intel page
- Backend exists: GET /api/intel/tek-validation
- Add a card showing which ancestral methods are validated by sensor data (NDVI/thermal/soil)
- Show method name, validation status, confidence score, supporting evidence
- Tests: card renders, handles no validations, shows correct method names
- WHY: "Ancestral knowledge validated by modern sensors" is the core FODECIJAL Cerebro narrative

### 6. Drone mission planning UI
- Backend exists: GET /api/farms/{id}/fields/{id}/missions/mission-plan
- Add a section to field.html showing planned flight path, estimated coverage, battery/time
- Tests: mission card renders, handles no mission data, shows correct units
- WHY: Shows FODECIJAL that Cerebro doesn't just analyze — it plans the data collection too

### 7. Disease risk identification panel on field detail page
- Backend exists: GET /api/farms/{id}/fields/{id}/disease-risk + POST /identify
- Expand the disease section in field.html beyond just the risk level — show identified diseases, confidence, recommended treatments
- Tests: disease panel renders with identified diseases, handles no diseases, shows treatment links
- WHY: Disease identification is a key differentiator — show Cerebro can spot problems early

### 8. Frontend alert configuration UI on farm dashboard
- Backend exists: GET/POST/PUT /api/farms/{id}/alert-config
- Add a settings gear icon next to Notificaciones panel that opens a config form (health floor, NDVI min, temp max)
- Tests: config form opens, saves thresholds, reflects current values
- WHY: Shows Cerebro adapts to individual farm needs — personalization for FODECIJAL demo

---

### BLOCKED
### 9. WhatsApp chatbot MVP (needs WhatsApp Business API token)
- Reference architecture: Farmer.Chat (830K users, $0.35/farmer) — see knowledge.md "WhatsApp Reference Architecture"
- Additional reference: Krushak AgriChat Bot (github.com/astronova001/Krushak-Agri-Chat-Bot) — Django + Gemini + WhatsApp with voice + multi-language via LLM prompting (no separate NLP pipeline needed)
- Pattern: Whisper ASR → translate to English → Claude API RAG → translate to Spanish → TTS
- Progressive onboarding: Start → Category → Crop Selection → voice/text query
- Follow-up suggestions increase engagement 45%
- Use cultivOS knowledge bases (fertilizers, ancestral, crops) as RAG source
### 10. Voice-to-insight pipeline (blocked on WhatsApp)

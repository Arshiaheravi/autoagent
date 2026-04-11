# Backlog — FODECIJAL Sprint (deadline May 14, 2026) | Impulsora deadline April 30, 2026

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 135. Per-field treatment schedule suggestion
- NEW endpoint: GET /api/farms/{farm_id}/fields/{field_id}/upcoming-treatments — combines last TreatmentRecord date + crop phenology stage + weather forecast → suggests next 3 treatment windows with treatment_type, recommended_date, reason_es
- Pure service. Degrade if no forecast or phenology data.
- Tests: recent treatment → next window is far, critical growth stage → window sooner, missing phenology → generic schedule, unknown field → 404
- WHY: Actionable daily intelligence. Farmer wakes up and sees "apply compost Friday, weather clear, maize at flowering stage."

### 136. Regen scorecard PDF report
- NEW endpoint: GET /api/farms/{farm_id}/regen-scorecard/export.pdf — PDF version of the regenerative scorecard with farm name, date, per-field metrics (organic_pct, SOC trend, synthetic inputs avoided, biodiversity score), overall readiness percentage
- Uses FPDF2 (already in requirements). Pure service wrapping existing regen_scorecard service.
- Tests: returns bytes with content-type application/pdf, unknown farm → 404, empty farm → PDF with zero-value rows
- WHY: FODECIJAL certification bodies need printable audit evidence, not just CSV. PDF is expected format for grant submissions.

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

---

## Notes
- #117 completed: date-range filter on GET /api/alerts/history. 8 tests, 2585 total.
- #120 + #131 completed (session #267 ghost): regen scorecard CSV export + treatment_cost.py cleanup. 6 tests, 2603 total.
- #126 completed (session #268): WhatsApp query simulator at POST /api/demo/farmer-query. 19 tests, 2622 total.
- #128 completed (session #269): Organic certification readiness check at GET /api/farms/{id}/certification-readiness. 10 tests, 2632 total.
- #124 completed (session #270): Per-farm executive summary at GET /api/farms/{id}/executive-summary. 5 tests, 2637 total.
- #125 completed in treatment_cost_effectiveness.py — removed.
- #129 completed (session #274): Water use efficiency at GET /api/farms/{id}/fields/{id}/water-efficiency. 9 tests, 2655 total.
- #130 completed (session #276 ghost): Agronomist tips knowledge base at GET /api/knowledge/agronomist-tips. 16 tips seeded, 7 tests, 2662 total.
- #132 completed (session #278): Seasonal yield forecast at GET /api/farms/{id}/yield-forecast. 7 tests, 2669 total.
- #114, #116, #119 removed — already implemented.

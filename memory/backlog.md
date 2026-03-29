# Backlog — FODECIJAL Sprint (deadline May 14, 2026)

## TDD Rules
- Write failing tests FIRST, then implement until they pass
- One task per session, no scope creep

## Priority: Features that make FODECIJAL demo compelling + strengthen the grant application

---

### 97. TEK ancestral knowledge validation page at /tek
- API exists: GET /api/intel/tek-validation
- Method cards with trust scores from farmer feedback, usage counts, effectiveness ratings, regional context
- Tests: page loads, method cards render with trust scores, filter by method type works
- WHY: VALIDATES traditional knowledge with data — core FODECIJAL differentiator. No competitor does this.

### 98. Comprehensive field intelligence page at /inteligencia
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/intelligence
- Farm/field selector → unified view showing ALL Cerebro data: health, NDVI, thermal, soil, microbiome, weather, growth stage, disease risk, yield prediction, carbon, treatments, sensor fusion
- Tests: page loads, all data sections render, empty sections show placeholder, farm/field selector works
- WHY: The "one page to rule them all" — shows the complete AI intelligence pipeline in a single view for FODECIJAL demo

### 99. Seasonal comparison page at /estaciones
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/seasonal-comparison
- Farm/field selector → side-by-side temporal (rainy) vs secas (dry) season comparison: health scores, treatments applied, NDVI averages
- Tests: page loads, season cards render with metrics, comparison table shows deltas
- WHY: Shows how management practices translate across Jalisco's agricultural seasons — proves platform understands local agronomic cycles

### 100. Yield prediction page at /rendimiento
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/yield
- Farm/field selector → yield estimate card (predicted kg/ha, ±uncertainty band), contributing factors breakdown (health score, NDVI, soil, weather), confidence level
- Tests: page loads, yield card renders with estimate range, farm/field selector works, empty state shows placeholder
- WHY: AI predicting crop outcomes = strongest FODECIJAL value prop. Yield → revenue → ROI. Every farm wants to know "how much will I harvest?"

### 101. Unified action timeline page at /acciones
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/action-timeline
- Farm/field selector → 7-day calendar of recommended actions (irrigation, treatments, monitoring), priority badges, action type icons
- Tests: page loads, action cards render with dates and priorities, farm/field selector works
- WHY: Actionable intelligence in one view — FODECIJAL reviewers see the AI telling farmers exactly what to do each day

### 102. Data completeness dashboard at /completitud
- API exists: GET /api/farms/{farm_id}/data-completeness
- Farm selector → completeness score (0-100%), breakdown by data source (NDVI, thermal, soil, weather, treatments), missing data recommendations
- Tests: page loads, completeness score renders, breakdown cards show per-source status
- WHY: Shows platform self-awareness — AI knows what data it has and what it needs. Trust signal for FODECIJAL reviewers evaluating TRL maturity

### 103. Seasonal alerts page at /alertas-estacionales
- API exists: GET /api/farms/{farm_id}/seasonal-alerts
- Farm selector → TEK calendar-based alerts for current season, crop-specific preparacion/siembra/cosecha/mantenimiento alerts with timing
- Tests: page loads, alert cards render with type badges, farm selector works
- WHY: Ancestral knowledge (TEK) driving real-time alerts — core FODECIJAL differentiator. No competitor connects indigenous calendars to actionable field alerts

### 104. Intervention ranking page at /intervenciones
- API exists: GET /api/farms/{farm_id}/fields/{field_id}/intervention-scores
- Farm/field selector → ranked treatment cards sorted by predicted impact, cost-effectiveness ratio, organic/ancestral badges
- Tests: page loads, intervention cards render sorted by score, farm/field selector works
- WHY: AI-prioritized treatment recommendations with cost analysis — shows Cerebro making economically optimal regenerative decisions

### 105. Treatment effectiveness report page at /efectividad
- API exists: GET /api/intel/treatment-effectiveness-report
- Cross-farm treatment effectiveness analysis — which treatments work best, before/after health deltas, usage frequency
- Tests: page loads, effectiveness cards render with delta values, stats strip shows aggregate metrics
- WHY: Evidence-based treatment validation — proves the platform learns what works over time. Critical for FODECIJAL's "scientific rigor" criterion

---

### BLOCKED
### 20. WhatsApp chatbot MVP (needs WhatsApp Business API token)
- Reference architecture: Farmer.Chat (1M+ users, $0.35/farmer) — see knowledge.md "WhatsApp Reference Architecture"
- Pattern: Whisper ASR → translate to English → Claude API RAG → translate to Spanish → TTS
### 21. Voice-to-insight pipeline (blocked on WhatsApp)

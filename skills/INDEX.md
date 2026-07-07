# Skill Library — Quick Reference

Read this first to find the right skill file before starting any task.

## Skill scopes

- **Universal**: safe for every project (`coding`, `testing`, `debugging`, `git`, `security`, `performance`, `clean-architecture`, `quality-standards`, `agent-patterns`, `research`, `audit`).
- **Department**: generally reusable, but tied to a department workflow such as design, communications, documents, research, replication, or MCP building.
- **Project-domain**: hidden from a project's prompt unless that project enables `project_domain` in its config (enforced at runtime by the skill gate). Current project-domain skills: `project_context`, `design`, `brand-guidelines`, `bilingual-parallel-positioning`, `copy-tone-calibrator`, `cultivos-voice-guide`, `crop-analysis`, `agronomist`, `drone-ops`, `data-pipeline`, `field-intelligence`, `quant-strategy`, `expansion`. Generic design/brand work routes to `ui-stack.md` instead.

## When to use each skill

| Task type | Skill file | Key workflow it provides |
|---|---|---|
| Any CultivOS/Jaqemate copy — register selection | `copy-tone-calibrator.md` | Picks correct register (VC pitch / open exposition / farmer-direct / academic / institutional MX) — loads before any copy task |
| Any copy with numbers, stats, regulatory refs, claims | `claim-source-discipline.md` | Forces every stat to have a defensible source or get cut — known-offender list (exit multiples, DGAC, drone hours) |
| EN/ES parallel copy work | `bilingual-parallel-positioning.md` | Parallel positioning not translation — EN/ES versions diverge intentionally by market |
| CultivOS / Cerebro / Cosechera brand voice | `cultivos-voice-guide.md` | Canon phrasings, do/don't list, approved terms, factual canon, verified quotes |
| Every session — agent meta-rules | `agent-patterns.md` | Failure modes, planning, verification contract, self-critique |
| Every session — code quality | `clean-architecture.md` | Import style, models, health probes, rate limiting, config, logging, tier enforcement (from PolyEdge) |
| Every session — accuracy | `quality-standards.md` | Two-commit TDD proof, behavioral test assertions, META validation, scope declaration |
| End-to-end product features, UX + architecture decisions, council debate | `elite-product-council.md` | Shared quality bar, implementation sequence, debate protocol, polish checklist |
| Writing Python backend code | `coding.md` | Evidence-first, minimal change, route/service/model patterns |
| Debugging a bug or test failure | `debugging.md` (+ `agent-patterns.md` FM-8 Error Cascade) | 5-step systematic process: read → reproduce → isolate → fix → verify |
| Security review / input validation | `security.md` | OWASP checklist, SQL injection, secrets, admin auth, user input |
| Slow route / performance issue | `performance.md` | N+1 queries, async blocking, caching, parallel fetches |
| Writing tests or fixing test failures | `testing.md` (+ `quality-standards.md` for two-commit proof) | Test-first spec, patching rules, what "tests pass" means |
| Git commits and pushes | `git.md` | Two-repo protocol, commit message format, pre-commit checks |
| New UI / landing / app frontend | `ui-stack.md` | Modern stack (framework + design engine) — agency leads the build |
| New UI / landing / app frontend — design ENGINE (agency leads) | `ui-stack.md` | Framer Motion + UI/UX Pro Max skill + frontend-design + 21st.dev. Out-designs Claude Design on produced products |
| Design-system manifest, drift enforcement, deck exports, fast mockups | `claude-design.md` | SUPPORTING tool only. Extractor (drift signal) + Claude Design for enforcement/PDF-PPT/mockups. Agency leads the build; per-brand systems |
| Playwright UI checks | `playwright.md` | How to run checks, pass/fail criteria, recon-then-action pattern |
| Research and web search tasks | `research.md` | Search strategy, evaluation criteria |
| UI/UX design changes | `design.md` | Dark theme rules, card aesthetic patterns, anti-AI-slop principles |
| Building Claude API features | `claude_api.md` | Model selection, streaming, tool use, common pitfalls |
| Article/screenshot distillation via Telegram | `elite-product-council.md` → see engine/article_distiller.py | Send text or photo to bot → Claude distills and files to brain/distilled.md |
| Pre-commit quality audit | `audit.md` | 8-person virtual senior dev team review — security, UX, performance, compliance |
| Excel / spreadsheet output | `xlsx.md` | openpyxl formulas, pandas export, financial color coding, zero error rules |
| PDF generation or reading | `pdf.md` | pypdf merge/split, pdfplumber extract, reportlab create, FileResponse return |
| Word document (.docx) | `docx.md` | docx-js creation, unpack/edit XML, critical page size + table rules |
| PowerPoint presentation (.pptx) | `pptx.md` | PptxgenJS creation, unpack/repack XML, design principles |
| MCP server development | `mcp-builder.md` | 4-phase workflow, TypeScript SDK, tool naming, evaluation |
| Self-contained HTML artifact | `web-artifacts.md` | React+Tailwind+shadcn bundle into single HTML file |
| Visual themes for docs/slides | `theme-factory.md` | 10 preset themes, apply consistently, custom theme generation |
| Generative / algorithmic art | `algorithmic-art.md` | p5.js, seeded randomness, parameter controls, single HTML output |
| Long-form document writing | `doc-coauthoring.md` | 3-stage co-authoring, section-by-section, reader testing |
| Internal team updates | `internal-comms.md` | 3P updates, incident reports, status reports, formatted templates |
| Brand color + font system | `brand-guidelines.md` | StockCards palette, Anthropic palette, CSS variable rules |
| Animated GIFs for Slack | `slack-gif.md` | PIL + imageio, emoji/message sizes, animation techniques |
| Creating new skill files | `skill-creator.md` | Skill file format, quality checklist, when to create vs reuse |
| Visual art / posters / design images | `canvas-design.md` | 2-phase: philosophy (.md) then canvas (.png/.pdf), 90% visual 10% text |
| Replicate/clone website, post, or screenshot reference | `replicate.md` | capture (Playwright/image) → spec (Claude Opus vision) → human annotate → council → executor. CLI: `autoagent replicate <url|image>` |
| NDVI, thermal, health scoring, crop disease | `crop-analysis.md` | NDVI interpretation, health score formula, seasonal calibration, disease lookup |
| Treatment recommendations, organic practices, soil health | `agronomist.md` | Treatment protocol format, organic-first, water budget, natural fertilizers |
| Drone flight planning, fleet management, AFAC compliance | `drone-ops.md` | Mission planner, weather go/no-go, battery rotation, fleet specs |
| Image ingest, georeferencing, storage, audio processing | `data-pipeline.md` | Pipeline stages, data formats, quality validation, voice note processing |
| WhatsApp alerts, farmer communication, dashboard, trends | `field-intelligence.md` | Alert composer, Don Manuel test, bilingual rules, onboarding flow |
| Yield prediction, ROI, accuracy tracking, financials | `quant-strategy.md` | Accuracy monitor, yield backtest, ROI calculator, financial reports |
| New markets, corridor expansion, research, localization | `expansion.md` | Market readiness checklist, localization audit, research domains |

## Common task workflows (cultivOS)

**Add a new crop analysis function:**
1. Write function in `src/cultivos/services/crop/` (pure — arrays in, results out, no I/O)
2. Write tests immediately (see testing.md)
3. Wire through: service → API route → register in app.py

**Add a new API endpoint:**
1. Create route in `src/cultivos/api/newroute.py`
2. Register with `app.include_router()` in `src/cultivos/app.py`
3. Write 3 tests: happy path, not-found, error case

**Add a new service (e.g., pipeline stage, treatment engine):**
1. Create service in `src/cultivos/services/{domain}/`
2. Keep it pure — business logic only, no HTTP concerns
3. Create Pydantic models in `src/cultivos/models/`
4. Create thin route in `src/cultivos/api/` that calls the service
5. Tests for service logic + route integration

**Drone-to-alert full pipeline:**
1. Flight Ops plans mission (see drone-ops.md)
2. Data Engineer ingests + processes images (see data-pipeline.md)
3. Crop Analyst scores health (see crop-analysis.md)
4. Agronomist generates treatment (see agronomist.md)
5. Field Intelligence sends WhatsApp alert (see field-intelligence.md)

**Fix a broken test:**
1. Run `PYTHONPATH="$PWD/src" pytest tests/ --collect-only -q` — check for import errors first
2. Read the assertion error literally — it usually names the cause
3. Patch at the namespace where the name is looked up (see testing.md)

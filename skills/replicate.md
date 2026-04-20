# Skill: Replicate (URL or Image → Build Plan)

**When to use**: Seb drops a website URL, social post, or design screenshot and says
"clone this / replicate this / build this." Terminal-native port of Anthropic's
Claude Design (Opus 4.7 Labs product) — capture reference, extract spec, Seb
annotates, executor builds.

**When NOT to use**: original design from text prompt (use `canvas-design.md` or
`ui-stack.md`). Reviewing an OWN page for regressions (use `visual_check.py`).

## Three-phase workflow

### Phase 1 — Capture

Input is one of:
- URL (public web page)
- Local image path (.png / .jpg / .webp)
- Directory of reference assets

`engine/replicator.py::capture(src)` handles both:
- URL → Playwright launches Chromium, screenshots at 1440×900 and 390×844,
  dumps full-page HTML, extracts `<meta>` + computed stylesheet tokens
- Image → read bytes, base64-encode for vision call

Artifacts written to `brain/replicate/<slug>/`:
- `desktop.png`, `mobile.png`
- `dom.html` (URL only)
- `source.txt` (URL or image path)

### Phase 2 — Spec

`engine/replicator.py::extract_spec(capture)` calls Claude Opus 4.7 with the
screenshot(s). Returns structured brief JSON:

```json
{
  "movement": "one-or-two-word philosophy",
  "layout": {"structure": "grid|flex|stacked", "sections": [...]},
  "palette": {"bg": "#xxx", "surface": "#xxx", "accents": ["#xxx"], "text": "#xxx"},
  "typography": {"display": "...", "body": "...", "mono": "..."},
  "components": [{"name": "Hero", "notes": "..."}, ...],
  "motion": ["fade-up on scroll", "..."],
  "copy": {"headline": "...", "subhead": "...", "cta": "..."},
  "assets_needed": ["logo", "hero-image", "..."],
  "tech_stack_hint": "React+Tailwind | vanilla HTML | ..."
}
```

Written as `brief.md` (human-readable) + `brief.json` (machine-readable).

### Phase 3 — Handoff

`engine/replicator.py::handoff(brief_path, ctx)`:
1. Telegram notify Seb — "Replica brief ready. Annotate or approve."
2. Wait for `brief.md` edits (Seb adds constraints, changes palette, vetoes sections)
3. `council.convene_council()` reviews brief — 3-stage multi-model check
4. Write approved brief to project backlog as a new task:
   `Replicate: <url-or-image-slug> per brief brain/replicate/<slug>/brief.md`
5. Executor picks it up on next WORK session — builds per brief + agency UI stack
   (`ui-stack.md`: Framer Motion + shadcn + 21st.dev layouts)

## Design-system merge (optional)

If target project has a `frontend/styles.css` or `tailwind.config.ts`,
`replicator.merge_design_system(brief, ctx)` overrides `palette` + `typography` with
project's existing tokens. Keeps agency output on-brand — mirrors Claude Design's
"reads codebase for design system" behavior.

## Critical rules

- Screenshot + DOM beats screenshot alone — always grab both for URLs
- Seb-in-loop mandatory before build — spec is a draft, not a contract
- Cap single capture at 2 viewports — no full-device-matrix bloat
- Never build production code in Phase 2 — spec only. Building is executor's job.
- Attribution: replica briefs must name the source URL in `brief.md` header.
  Agency does NOT ship clones as original work.

## CLI usage

```bash
autoagent replicate https://example.com
autoagent replicate ~/Downloads/landing-screenshot.png
autoagent replicate https://example.com --project cultivOS  # merge with project design system
autoagent replicate https://example.com --no-wait           # skip human annotation, straight to council
```

## Output location

- Artifacts: `brain/replicate/<slug>/`
- Backlog task: `~/.autoagent/projects/<project>/memory/backlog.md` (prepended)
- Logs: `logs/replicate-<slug>.log`

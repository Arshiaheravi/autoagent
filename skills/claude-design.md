# Skill: Claude Design (Agency Design↔Code Standard)

**When to use**: Any non-trivial UI work across agency projects — new pages,
redesigns, marketing sites, dashboards, investor mockups, or fixing visual
drift. This is the agency-wide design layer. It sits ABOVE `ui-stack.md`
(the toolkit) and standardizes *how* every project moves between design and code
so future work lands in unison.

**What Claude Design is**: Anthropic's hosted design tool (beta, paid plans, web
+ desktop). It imports a design system (from a repo, design files, or codebase),
builds with the project's *real* components/tokens, and **self-checks its output
against the design system before you see it**. It pairs bidirectionally with
Claude Code: hand a design off to build, or start in Code and sync design
projects from the terminal. Exports to PDF/PPTX and other tools.

It is external SaaS — you do not "install" it into a repo. You adopt the
*workflow* below and keep each project's design system clean so the import is
high-quality.

---

## The unison principle (locked 2026-06-18)

**Unified workflow, per-brand systems.** Every agency project uses Claude Design
the same way. Each project keeps its OWN brand tokens — VNG, ChefOS, cultivOS,
RedHunter, Hungry Cooks, 86 Clean Co are intentionally distinct and must NOT be
flattened into one look. "In unison" = identical process + tooling + manifest
convention, not identical visuals.

What is shared across the agency:
1. The **manifest convention** — every project's design system lives at
   `<project>/design/` (`design-system.json` + `DESIGN_SYSTEM.md`).
2. The **extractor** — `autoagent/scripts/extract_design_system.py` produces that
   manifest from a project's CSS.
3. The **workflow** below.
4. The **toolkit** — `ui-stack.md` (Framer Motion, ui-ux-pro-max, frontend-design,
   21st.dev) is the code-layer execution.

What is NOT shared: colors, type, voice, component personality — those are
per-brand. See `brand-guidelines.md` for per-brand tokens.

---

## Workflow (every UI task)

1. **Extract the design system FIRST.** Don't import a drifted stylesheet into
   Claude Design — you'd import the drift. Run the extractor:

   ```bash
   python3 autoagent/scripts/extract_design_system.py <project-dir|css-file> --name <Brand>
   ```

   Writes `<project>/design/design-system.json` + `DESIGN_SYSTEM.md`. The output
   reports a **drift signal** (class-prefix families with many variants) and
   **redefined tokens** (same `--var` defined more than once). Review these — they
   are the consolidation backlog.

2. **Consolidate before treating as canon.** If the drift signal is loud (e.g.
   cultivOS: `treatment-*` 46 variants, `intel-*` 44), that's the real problem.
   Fix the worst offenders or note them; the goal is a system Claude Design can
   enforce, not a snapshot of the mess.

3. **Import into Claude Design.** Point it at the repo or hand it
   `DESIGN_SYSTEM.md` / `design-system.json`. Build new screens on the canvas
   against the brand system. Claude Design self-checks against the system before
   showing output — this catches the exact bug class the agency keeps hand-fixing
   (zero-CSS classes, off-token colors, nav variants).

4. **Sync to Claude Code (both directions).**
   - Design → build: hand the canvas design to Claude Code to generate the real
     code (vanilla HTML/CSS for cultivOS-style projects, components for framework
     projects).
   - Code → design: pull an existing page onto the canvas to edit/iterate, then
     sync back.

5. **Verify against the system.** After build, re-run the extractor and diff: new
   tokens should reuse existing ones; new components should not add a 47th
   `treatment-*` variant. Playwright check per `playwright.md`.

6. **Export for stakeholders.** PDF/PPTX for pitches (ITESO, JPL, investors).
   Beats hand-built decks for mockups.

---

## Stack-fit caveat (and the migration lever)

Claude Design's "real components" superpower needs a component layer
(React/Vue/etc). Vanilla HTML/CSS projects (cultivOS today: 87 hand-rolled
pages, one `styles.css`) get the **token/style-system enforcement + mockups**
value now, but not component reuse — there are no components to reuse.

→ This is a concrete argument to migrate vanilla frontends to a component layer.
The agency migrates stacks (see memory `feedback_agency_frontend_dev`). Once a
project has components, the canvas↔Code loop pays off fully. Don't hedge new
projects into vanilla "to keep it simple" — start them component-based so they're
Claude-Design-native from day one.

Beta caution: use Claude Design for design / mockups / new screens. Don't bet a
large production rollout on it until out of beta.

---

## Default for new projects

New agency frontends start component-based (Next.js/React + Tailwind + shadcn per
`web-artifacts.md`) with a `<project>/design/` manifest from day one, so they are
Claude-Design-native and stay in unison with the agency workflow.

## Cross-references

- `ui-stack.md` — the code-layer toolkit (Framer Motion, ui-ux-pro-max, frontend-design, 21st.dev)
- `brand-guidelines.md` — per-brand tokens (the per-brand half of the unison principle)
- `design.md` — project-specific visual rules / anti-AI-slop
- `canvas-design.md` — static visual art (not app UI)
- `playwright.md` — verify rendered output
- `autoagent/scripts/extract_design_system.py` — the manifest extractor

## Anti-patterns

- Importing a raw, drifted stylesheet into Claude Design → it learns the drift.
  Always extract + review the drift signal first.
- Building one design system across distinct brands → flattens brand identity.
  Per-brand tokens, shared workflow.
- Treating Claude Design as a code generator only — its value is the
  design-system self-check loop, not just output.
- Starting a new frontend in vanilla HTML "for speed," then wishing it were
  Claude-Design-native. Start component-based.

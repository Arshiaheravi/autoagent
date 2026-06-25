---
name: claim-source-discipline
description: Use this skill ANY time Sebastián is writing or reviewing copy that contains numerical claims, percentages, market sizing, regulatory references, comparative claims, financial projections, savings statistics, drought/climate stats, yield improvements, exit multiples, or named government programs. Triggers on landing pages, pitch decks, grant applications (FODECIJAL, Impulsora, NRC-IRAP, NSERC, CAAIN, SR&ED), investor materials, partnership briefs, marketing copy, and anything where a stat will be on a public surface or in front of an evaluator. Enforces the rule that every numerical or factual claim either has a defensible primary source or gets cut. This is high-leverage because Sebastián's memory explicitly flags repeated claim/source failures (inflated savings percentages, regulatory body confusion, exit multiples without comp anchors, drought stats without dates) — use proactively even if he doesn't ask.
---

# Claim & Source Discipline

## The rule

Every numerical or factual claim in copy meets one of two standards before it ships:

1. **Has a defensible primary source** — citation present, source named, date stamped where the underlying figure changes over time
2. **Is qualitatively framed as estimation, not assertion** — "in the order of," "we are targeting," "preliminary modeling suggests"

A claim that meets neither standard gets cut. No exceptions for "it sounds about right" or "I've seen this number elsewhere."

This discipline exists because credibility loss from one wrong number is permanent with sophisticated readers (FODECIJAL evaluators, Canadian academics, biotech VCs). One unsourced "84% of municipios" or one wrong regulatory body name is enough to lose the room.

## Source hierarchy

When sourcing a claim, prefer higher-tier sources. Use the lowest-tier source only when no higher-tier source exists, and acknowledge the limitation in the framing.

| Tier | Source type | Examples |
|---|---|---|
| 1 | Primary government / agency data | INEGI ENA, CONAGUA, CONABIO, AFAC bulletins, OMAFRA Pub 60, Statistics Canada, AAFC reports, SEMARNAT, USDA NASS |
| 2 | Peer-reviewed research | MDPI Sustainability, Springer journals, Nature, Science, agricultural-science journals with DOI |
| 3 | Named industry reports | McKinsey, Gartner, BCG, named consultancy reports with publication date |
| 4 | Direct company filings or press releases | SEC 10-K, earnings releases, official corporate press releases |
| 5 | Reputable trade press | RealAgriculture, BusinessWire, PRNewswire, named trade publications |
| **Avoid** | Blog posts, undated stats, secondary aggregators, "studies show" without naming the study |

## The known-offender list

Sebastián's prior copy has repeatedly produced these errors. Check explicitly for each one when reviewing or drafting.

### Exit multiples
- **Bad:** "8–12× SaaS multiple at exit," "$80M–$180M exit thesis"
- **Why bad:** No comp anchors. Public ag-SaaS multiples in 2025–2026 are running 5–8×, not 8–12×. The claim invites pushback.
- **Fix:** Either name comparable transactions (Farmers Edge pre-pivot, Indigo, Conservis, Granular acquisition) with their multiples and dates, or strip exit math from public surfaces and keep it for the data room.

### Regulatory body names (Mexico)
- **Bad:** "DGAC regulates drone operations in Mexico"
- **Right:** **AFAC** (Agencia Federal de Aviación Civil) regulates drone operations in Mexico, replacing DGAC in 2019.
- **Why this matters:** Any Mexican aviation, agronomic, or institutional evaluator will spot DGAC instantly — it dates the document and signals the team isn't current.

### Drone operating hours under AFAC
- **Bad:** "14 productive hours per day" with drone operations
- **Why bad:** AFAC permits daytime-only operations. The 14-hour claim is non-compliant and verifiable.
- **Fix:** Use realistic daytime windows. Cite AFAC operational rules.

### Drought / climate statistics
- **Bad:** "84.8% of municipios in drought" (undated)
- **Right:** "84.8% of Mexican municipios in drought as of [specific date], CONAGUA Monitor de Sequía"
- **Why this matters:** Drought stats change weekly. An undated stat is wrong as soon as the next bulletin lands.

### Plan México 2030
- **Bad:** Asserting that "Plan México 2030 prioritizes agricultural digitization" without verification
- **Why bad:** Plan México is a real federal program but its priorities should be verified against the current published version before the claim ships.
- **Fix:** Verify against the current Plan México document. Quote the priority section directly with page reference, or rewrite around a verified federal priority (e.g., specific CONAHCYT or SADER program).

### Yield and savings percentages
- **Bad:** "30% input savings" or "20% yield improvement" without source
- **Right:** "15–25% input cost reduction (MDPI Sustainability 2025 meta-analysis, 85 studies, 1,472 farm observations)"
- **Why this matters:** Agronomic claims are domain-checked by anyone with a relevant background. A correctly cited modest claim beats an inflated uncited claim every time.

### Drone bundle pricing
- **Bad:** Claims about Agras T100 bundle pricing that double-count batteries, generator, charger, DJI Terra/SmartFarm
- **Why bad:** Prior decks have been caught double-counting ~$328K MXN in components. Any DJI dealer or precision-ag operator will spot this.
- **Fix:** Verify against current dealer pricing. Itemize what's in the bundle.

### "First in market" / "only" claims
- **Bad:** "The only direct-to-farmer specialty-crop intelligence layer"
- **Better:** Frame as a market vacuum with sourced support — Deveron exited (RealAgriculture, Nov 2025), Farmers Edge pivoted B2B (BusinessWire, Dec 2025) — rather than asserting absolute uniqueness.

### Patent claims
- **Bad:** "Provisional patent on 3-layer architecture (action / intelligence / data)"
- **Why bad:** Layered software architecture is not patentable subject matter under USPTO §101 or IMPI equivalent. The claim collapses on first technical scrutiny.
- **Fix:** Either cite a specific algorithmic process that a patent agent has confirmed is filable, or reframe defensibility around trade secrets (bilingual training corpus, two-market dataset) and trademarks.

## Workflow when drafting

1. **Inventory.** Before writing, list every numerical or factual claim the section needs to support its argument.
2. **Source each.** For every item on the list, name the primary source. If you can't name it, the claim doesn't ship.
3. **Date-stamp.** For any claim where the underlying figure changes (drought, market size, regulatory state, prices), include the date or "as of [period]" framing.
4. **Cite inline.** Use the format that fits the surface — parenthetical citation for landing pages, footnoted citation for grants, full reference list for academic surfaces.

## Workflow when reviewing existing copy

1. **Highlight every number.** Read through and flag every number, percentage, comparative claim, and named program/agency.
2. **Demand a source for each.** If Sebastián drafted it, ask where it came from. Don't accept "I've seen this around."
3. **Check the known-offender list.** Run through the list above and verify each item explicitly.
4. **Propose cuts.** For any claim that can't be sourced or framed as estimation, propose either a source-supported replacement or a cut.

## Format conventions

### Inline citation (landing pages, marketing copy)
> 15–25% input cost reduction (MDPI Sustainability, 2025)

### Parenthetical with source list (decks)
> Specialty-crop direct-to-farmer intelligence-layer slot is open following Deveron asset sale (RealAgriculture, Nov 2025) and Farmers Edge B2B pivot (BusinessWire, Dec 2025).

### Formal citation (grants, academic)
Full author / title / journal / DOI / date in a sources block at end of document.

### Estimation framing (when source isn't available but claim is needed)
> *"On a 400-acre Ontario specialty-crop farm, OMAFRA, OPACA, and the MDPI 2025 meta-analysis suggest combined input savings and yield gains in the order of $80–120/acre. That's the range we're targeting in the Y1 pilot — to be measured, not asserted."*

The phrase "to be measured, not asserted" is the standard Sebastián-voice frame for estimation. Reuse it.

## Cross-references

- For audience-appropriate framing of sourced claims, see `copy-tone-calibrator`.
- For EN/ES parallel sourcing (Mexican vs Canadian primary sources), see `bilingual-parallel-positioning`.
- For CultivOS-specific factual canon (the exact stats that have been verified), see `cultivos-voice-guide`.

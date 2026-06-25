# Replica brief: https://anthropic.com

**Source kind:** url
**Movement:** Editorial Calm
**Generated:** 2026-04-20T17:21

## Notes
Calm editorial layout dominated by cream paper bg and a single serif display face — feels like a research journal, not a SaaS site. Contrast comes from one inky black feature slab and pill CTAs, not color. Whitespace, restrained type scale, and the inline-underline link treatment carry the brand.

## Layout
- Structure: `stacked`
- Sections: nav, hero-statement, featured-card-glasswing, latest-releases-grid, mission-and-link-list, mega-footer

## Palette
- bg: `#F0EEE6`
- surface: `#E8E4D8`
- accents: #1B1B1B, #C96442
- text: `#1B1B1B`
- muted: `#6B6B66`

## Typography
- Display: 'Styrene B', 'Söhne', 'Inter', system-ui, sans-serif
- Body: 'Tiempos Text', Georgia, 'Times New Roman', serif
- Mono: 'JetBrains Mono', 'Söhne Mono', ui-monospace, monospace
- Scale: display 5xl (clamp 48-72px) / sub 2xl / body base 16px / meta sm 13px uppercase tracked

## Components
- **nav**: Slim sticky top bar, cream bg, left wordmark 'ANTHROP\C', right links (Research, Economic Futures, Commitments, Learn) + dark pill 'Try Claude'.
- **hero**: Two-column: huge serif headline left with inline underlined links 'research' and 'products', short supporting paragraph right. Generous whitespace, ~120px top padding.
- **feature-card**: Full-width dark slab (#1B1B1B), rounded 12px. Left: serif title 'Project Glasswing', small caption, dark pill CTA 'Continue reading'. Right: abstract geometric mesh artwork (white wireframe on black).
- **release-cards**: 3-up grid on cream bg. Each card: 'Latest releases' eyebrow, serif title ('Claude Opus 4.7', 'Claude is a space to think', 'Claude on Mars'), date meta row (NEWS / CATEGORY / date), dark pill 'Read more'.
- **mission-link-list**: Left: serif statement 'At Anthropic, we build AI to serve humanity's long-term well-being.' Right: divider-separated row links with right-aligned tag labels (Responsible Scaling Policy / Academic Research / Corporate Index / Constitution).
- **footer**: Full-bleed black band. Anthropic 'A' mark top-left. 5-6 column linklist (Claude, Solutions, API, Research, Commitments, Company). Cream text on near-black. Address + socials bottom.
- **pill-button**: Pill, dark #1B1B1B, white label, ~14px tracked, padding 10x18, subtle hover lift.

## Motion
- fade-up 12px on scroll for headline + cards
- hero links underline draw on hover
- pill button background shift to #C96442 on hover
- feature-card mesh artwork slow parallax (4-8px)
- cursor-follow subtle highlight on dark slab

## Copy
- Headline: AI research and products that put safety at the frontier
- Subhead: AI will have a vast impact on the world. Anthropic is a public benefit corporation dedicated to ensuring its benefits and mitigating its risks.
- CTA: Try Claude

## Assets needed
- Anthropic 'A' logo mark
- wordmark 'ANTHROP\C'
- Project Glasswing geometric mesh artwork (SVG/PNG)
- release card thumbnails (optional)
- footer social icons (X, LinkedIn, YouTube)

**Tech stack hint:** Next.js + Tailwind + framer-motion (Webflow in production)

---

## Seb annotations

_Edit anything above, then approve. Adjust palette, veto sections, reword copy. When done, run:_ `autoagent replicate --resume <slug>`

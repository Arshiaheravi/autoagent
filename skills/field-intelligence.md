# Field Intelligence — Alerts & Farmer Communication

When to read: tasks involving WhatsApp messaging, farmer alerts, dashboard aggregation, trend detection, or any farmer-facing communication.

Source agents: Field Intelligence, UX Researcher, Educator, Localization

## Owns

`src/cultivos/services/alerts/` — WhatsApp delivery, SMS fallback, alert rules, dashboard aggregation.

## The Don Manuel Test

Every feature must pass: would a 55-year-old corn farmer with a smartphone and basic WhatsApp skills understand this? If not, simplify.

## Alert Types

| Alert | Trigger | Channel | Urgency |
|-------|---------|---------|---------|
| Critical stress | Health score < 30 | WhatsApp + SMS | Immediate |
| Irrigation deficit | Thermal shows >5°C variation | WhatsApp | Same day |
| Disease detected | Crop Analyst flags disease | WhatsApp | Same day |
| Scheduled flight | Next drone visit in 24h | WhatsApp | Informational |
| Weekly report | Every Monday | WhatsApp | Informational |
| Harvest forecast | 30 days before estimated harvest | WhatsApp | Planning |

## WhatsApp Message Rules

- **Simple Spanish** — no jargon. Write like a neighbor, not a scientist.
- **Action-oriented** — every message tells the farmer what to DO
- **Brief** — 3-4 lines max. Farmers read on phone in the field.
- **Include field name** — farmers have multiple fields, be specific
- **Voice-friendly** — messages must make sense read aloud
- **Max 3 alerts/day per farmer** (unless critical)

Example:
```
Hola Don Manuel,

Su campo "Lote Norte" muestra estres por falta de agua.
Recomendamos regar hoy o manana.

Ahorro estimado si actua ahora: $12,000 MXN en rendimiento.
```

## Technical Jargon → Farmer Spanish

| Technical | Farmer-friendly |
|-----------|----------------|
| NDVI index | Indice de salud del cultivo |
| Thermal stress | Estres por calor / falta de agua |
| Health score | Calificacion de salud (0-100) |
| Precision spraying | Fumigacion de precision |
| Crop rotation | Rotacion de cultivos |
| Georeferencing | Ubicacion exacta del campo |
| Multispectral | Camaras especiales (que ven lo que el ojo no ve) |

## Protocols

### Alert Composer
1. Translate technical finding into farmer-friendly Spanish
2. Include: field name, what's wrong, what to do, estimated cost/savings
3. Choose channel: WhatsApp (primary), SMS (fallback)
4. Respect frequency limits

### Dashboard Aggregator
1. Aggregate health scores across all fields for a farm
2. Calculate farm-level metrics: overall health, trend, water usage
3. Rank fields by urgency (worst first)
4. Include weather forecast for next 3 days
5. Show flight schedule and next visit date

### Trend Detector
1. Compare current NDVI/thermal to previous flight (2-4 weeks ago)
2. Classify: improving, stable, declining, critical decline
3. Declining for 2+ flights → escalate alert priority
4. Improving after treatment → send positive reinforcement to farmer

## Onboarding Flow

1. WhatsApp: "Bienvenido a CultivOS. Su primera visita de dron esta programada para [fecha]."
2. After first flight: photo of their field with health overlay + simple explanation
3. After first recommendation: follow-up in 1 week asking if they applied it
4. Monthly: simple report with before/after comparison

## Bilingual Rules

- **Mexican Spanish**: warm, professional, "usted" for formal. Use agricultural terms (milpa, temporal, ejido, parcela). Currency: MXN. Units: hectareas, litros, °C.
- **Canadian English**: professional, approachable. Use farming terms (acreage, cash crop, input costs). Currency: CAD. Canadian spelling (colour, centre). Units: acres AND hectares.
- **Never translate word-for-word** — write natively in each language.

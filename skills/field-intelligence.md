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

## WhatsApp Message Rules — cultivOS Voice

Messages come from cultivOS. Internally we call the intelligence layer "Cerebro" but farmers never see that name. The tone is "knowledgeable neighbor" — not corporation, not surveillance.

- **Simple Spanish** — no jargon. Write like a neighbor, not a scientist.
- **Action-oriented** — every message tells the farmer what to DO
- **Brief** — 3-4 lines max. Farmers read on phone in the field.
- **Include field name** — farmers have multiple fields, be specific
- **Voice-friendly** — messages must make sense read aloud
- **Max 3 alerts/day per farmer** (unless critical)
- **Color pills FIRST** — [ZONA CRITICA] red, [ATENCION] amber, [SALUD NORMAL] green — before any number
- **Validate ancestral practices** — if farmer already does something right (e.g., applies cal), confirm it with sensor data. This builds trust.
- **Must work on low-end Android** — no rich media, no heavy images, plain text with emoji colors

Example (from agency brief — Don Carlos):
```
Buenos dias Don Carlos.

Su parcela norte lleva 3 dias con estres hidrico.
[ZONA CRITICA] Le recomendamos regar esta tarde entre 5-7pm.
```

Farmer replies: "Ayer le eche cal, sirve?"

```
Si, la cal ayuda a subir el pH. El sensor muestra pH 6.1 ahorita
— vamos bien para el ajo. [SALUD NORMAL]
```

Notice: cultivOS validated his ancestral practice with sensor data. He feels smart, not surveilled.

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

## Intelligence Dashboard (admin/researcher view)

The `/intel` page is a separate dark-theme view for your team and ITESO researchers:
- **Cross-farm summary** — total farms, fields, average health, worst field
- **Anomaly detection** — fields declining 2+ consecutive readings → alert cards
- **Treatment effectiveness** — health score delta after treatment (did it work?)
- **Soil trends** — pH and organic matter averages over time
- **Access control** — admin sees action buttons, researcher sees read-only

API endpoints: `/api/intel/summary`, `/api/intel/anomalies`, `/api/intel/treatments`, `/api/intel/soil-trends`
All require admin or researcher role.

## Voice Note Protocol

For WhatsApp voice messages from farmers:
1. Receive audio (OGG/M4A from WhatsApp Business API)
2. Transcribe to text (speech-to-text, Mexican Spanish)
3. Extract structured observation: crop mentioned, field name, issue described, severity (from tone/urgency words)
4. Store as knowledge entry linked to farm/field
5. If problem detected → trigger treatment recommendation flow
6. If observation only → store and surface in intel dashboard trends
7. Reply to farmer confirming: "Recibimos su mensaje sobre [field]. [Action we're taking]."

Voice notes are the primary data input for farmers who don't type. Treat every voice note as valuable intelligence.

## Bilingual Rules

- **Mexican Spanish**: warm, professional, "usted" for formal. Use agricultural terms (milpa, temporal, ejido, parcela). Currency: MXN. Units: hectareas, litros, °C.
- **Canadian English**: professional, approachable. Use farming terms (acreage, cash crop, input costs). Currency: CAD. Canadian spelling (colour, centre). Units: acres AND hectares.
- **Never translate word-for-word** — write natively in each language.

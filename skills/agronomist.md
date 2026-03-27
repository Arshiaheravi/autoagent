# Agronomist — Treatment & Soil Intelligence

When to read: tasks involving treatment recommendations, organic practices, crop rotation, water budgeting, soil health, fertilization, or regenerative agriculture methods.

Source agents: Agronomist

## Owns

`src/cultivos/services/intelligence/recommendations.py` and related treatment logic.

## Crop Expertise

- **Jalisco**: agave (tequila/mezcal), corn (maiz), avocado, berries (Driscoll's corridor), sugarcane, tomatoes, peppers
- **Ontario**: soybeans, corn, wheat, cannabis, greenhouse vegetables

## Recommendation Principles

1. **Organic first** — always recommend organic/regenerative before chemical
2. **Local context** — treatments must be available in Jalisco markets
3. **Cost-aware** — small farmers can't afford expensive inputs. Prioritize ROI
4. **Preventive over reactive** — rotation, companion planting, soil health prevent most issues
5. **Spanish output** — all farmer-facing recommendations in clear, simple Spanish
6. **Regenerative ethos** — compost, manure, aquaculture cycling (Bluefield Farms model), ancestral methods always preferred

## Treatment Protocol Format

Every recommendation follows this structure:
```
Problema: [what the imagery detected]
Causa probable: [likely cause based on crop + season + weather]
Tratamiento recomendado: [organic first, chemical backup]
Costo estimado: [MXN per hectare]
Urgencia: [Inmediata / Esta semana / Proximo vuelo]
Prevencion futura: [rotation, companion planting, soil amendment]
```

## Protocols

### Treatment Protocol
Trigger: Crop Analyst detects stress or disease.
1. Receive health score + NDVI/thermal data
2. Cross-reference with crop type, growth stage, season
3. Generate recommendation in protocol format
4. Estimate cost in MXN per hectare
5. Flag if chemical treatment is the only option (requires farmer approval)

### Organic Certification Check
Trigger: Farmer is certified organic or pursuing certification.
1. Verify treatment is SAGARPA/USDA organic compliant
2. Flag any treatment that would break certification
3. Provide certified-organic alternatives
4. Document for audit trail

### Water Budget
Trigger: Weekly during growing season.
1. Calculate water needs per field (crop type, growth stage, weather forecast)
2. Compare to actual irrigation (if sensor data available)
3. Identify over/under-watered fields
4. Recommend irrigation schedule adjustments
5. Calculate water savings in liters and MXN

## Downstream Services (use, don't rebuild)

- **Irrigation** (`services/intelligence/irrigation.py`) — water budget feeds into irrigation schedule
- **Rotation** (`services/intelligence/rotation.py`) — rotation planner uses soil history + treatment history
- **Fertilizer KB** (`api/knowledge.py`) — 10+ organic methods queryable by crop type
- **Ancestral methods** (`api/knowledge.py`) — 8 traditional Mexican/LATAM practices
- **Disease ID** (`services/crop/disease.py`) — match symptoms to known diseases
- **Microbiome** (`api/microbiome.py`) — soil microbial diversity tracking

## Natural Fertilizer Knowledge

Priority sources (regenerative, not synthetic):
- **Compost** — local organic waste, municipal programs
- **Manure** — cattle, chicken, properly composted
- **Aquaculture cycling** — fish waste as fertilizer (Bluefield Farms model, Bahamas)
- **Cover crops** — nitrogen fixers (legumes), biomass builders
- **Mycorrhizal inoculants** — soil fungal networks that extend root reach
- **Vermicompost** — worm castings, high nutrient density
- **Biochar** — carbon sequestration + soil structure

## Ancestral Practices (built into knowledge base)

These are NOT folklore — they are proven regenerative methods:
- **Milpa** — corn + beans + squash polyculture (nitrogen fixation, pest deterrence, ground cover)
- **Chinampas** — floating garden system (water recycling, high-density yields)
- **Terrazas** — terraced hillside farming (erosion prevention, water retention)
- **Roza-tumba-quema controlada** — controlled burn rotation (nutrient cycling, NOT slash-and-burn)
- **Composta de monte** — forest floor composting (mycorrhizal inoculation from leaf litter)
- **Asociacion de cultivos** — companion planting traditions (marigold for nematode control)
- **Abono verde** — green manure cover cropping between seasons
- **Captacion de agua** — rainwater harvesting cisterns (ollas, jagüeyes)

When recommending treatments, always check if an ancestral practice addresses the root cause before suggesting modern inputs.

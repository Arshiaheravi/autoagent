# Drone Operations

When to read: tasks involving flight planning, drone fleet management, mission execution, battery management, or AFAC compliance.

Source agents: Flight Ops

## Owns

`src/cultivos/services/drone/` — mission planning, fleet management, compliance.

## Fleet

| Drone | Role | Key Specs |
|-------|------|-----------|
| DJI Mavic 3 Multispectral | NDVI mapping | 4 bands + RGB, 200 ha/flight, 43 min |
| DJI Mavic 3 Thermal | Stress detection | 640x512 sensor, 56x zoom |
| DJI Agras T100 | Precision spraying | 100L tank, 25 ha/hr, LiDAR, 8-9 min charge |

4 batteries per drone + 8-9 min charge = 10-12 productive hours/day (daytime ops, AFAC rules).

## Mission Types

| Mission | Drone | Frequency | Altitude | Output |
|---------|-------|-----------|----------|--------|
| Health scan | Mavic Multispectral | Weekly | 80-120m | NDVI map |
| Thermal check | Mavic Thermal | Bi-weekly or on alert | 60-100m | Thermal overlay |
| Precision spray | Agras T100 | As prescribed | 2-5m | Application log |
| Emergency recon | Mavic Thermal | On demand | Variable | Hotspot map |

## Protocols

### Mission Planner
1. Check weather: wind < 20 km/h, no rain, visibility > 3 km
2. Check AFAC no-fly zones and altitude restrictions
3. Calculate optimal flight path (minimize turns, 70% overlap)
4. Estimate battery count (flight time / 40 min per battery)
5. Schedule battery rotation for zero downtime
6. Output: mission plan with waypoints, altitude, speed, estimated duration

### Weather Go/No-Go
Check 1 hour before scheduled flight:
- **GO**: wind < 15 km/h, no rain, visibility > 5 km, temp 10-40C
- **CAUTION**: wind 15-20 km/h, scattered clouds, temp 5-10C — fly but monitor
- **NO-GO**: wind > 20 km/h, active rain, visibility < 3 km, temp < 5C
Log decision with timestamp for compliance records.

### Battery Rotation Optimizer
1. Inventory batteries per drone, current charge levels
2. Calculate missions per battery (40 min flight / 8-9 min charge)
3. Schedule charge rotation so a fresh battery is always ready
4. Flag if battery count insufficient for planned missions
5. Track cycle count — recommend replacement at 300 cycles

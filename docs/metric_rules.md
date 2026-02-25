# Metric Rules

Formulas and business rules for KPI computation in Silver/Gold layers.

---

## Core trip metrics

### Duration (minutes)
```sql
-- Yellow / Green
DATEDIFF('minute', tpep_pickup_datetime, tpep_dropoff_datetime)  -- or lpep_*
-- FHV / HVFHS
DATEDIFF('minute', pickup_datetime, dropoff_datetime)
-- HVFHS alternative (already stored)
trip_time / 60.0
```
**Pitfalls:**
- Negative duration → dropoff < pickup; filter out (`duration_min > 0`).
- Duration > 24h almost certainly data error; cap or exclude.
- `store_and_fwd_flag = Y` trips may have incorrect timestamps.

### Distance (miles)
```sql
-- Yellow / Green
trip_distance
-- HVFHS
trip_miles
-- FHV
NULL  -- not available
```
**Pitfalls:**
- `trip_distance = 0` with non-zero duration → meter malfunction or airport wait; exclude from speed calc.
- Implausibly large values (> 100 mi within NYC) → flag.

### Speed (mph)
```sql
CASE WHEN duration_min > 0 AND trip_distance > 0
     THEN trip_distance / (duration_min / 60.0)
     ELSE NULL END
```
**Pitfalls:** > 60 mph sustained in NYC = suspect; flag for DQ.

---

## Revenue metrics

### Total revenue per trip

**Yellow / Green:**
```sql
total_amount  -- already includes all components except cash tips
-- OR reconstruct:
fare_amount + extra + mta_tax + tip_amount + tolls_amount
  + improvement_surcharge + congestion_surcharge
  + COALESCE(airport_fee, 0) + COALESCE(cbd_congestion_fee, 0)
```

**HVFHS:**
```sql
base_passenger_fare + tolls + bcf + sales_tax + congestion_surcharge
  + COALESCE(airport_fee, 0) + COALESCE(cbd_congestion_fee, 0) + tips
-- driver_pay excludes commission; use base_passenger_fare for gross revenue
```

**FHV:** no fare data — revenue KPIs not computable.

### Fare per mile
```sql
fare_amount / NULLIF(trip_distance, 0)   -- yellow/green
base_passenger_fare / NULLIF(trip_miles, 0)  -- HVFHS
```

### Fare per minute
```sql
fare_amount / NULLIF(duration_min, 0)
```

---

## Tip metrics

### Tip rate (%) — credit card trips only
```sql
CASE WHEN payment_type = 1 AND fare_amount > 0
     THEN tip_amount / fare_amount * 100
     ELSE NULL END
-- HVFHS:
CASE WHEN tips > 0 THEN tips / NULLIF(base_passenger_fare, 0) * 100
     ELSE NULL END
```
**Pitfalls:**
- Yellow/Green `tip_amount` = 0 for cash payments (`payment_type = 2`) — **do not include cash trips in tip rate denominator**.
- Filter `payment_type IN (1)` before computing mean tip rate.
- HVFHS `tips` is total; no flag distinguishing CC vs cash.

---

## Zone-level KPIs (monthly, stakeholder requirement)

| KPI | Formula | Dataset |
|-----|---------|---------|
| Trip count | `COUNT(*)` | All |
| Total revenue | `SUM(total_amount)` | Yellow/Green; for HVFHS use reconstructed |
| Avg fare | `AVG(fare_amount)` | Yellow/Green |
| Avg duration (min) | `AVG(duration_min)` | All |
| Avg distance (mi) | `AVG(trip_distance)` | Yellow/Green/HVFHS |
| Tip rate (%) | CC trips only | Yellow/Green |
| Shared ride % | `SUM(shared_match_flag='Y') / COUNT(*)` | HVFHS |
| Airport trips | `SUM(airport_fee > 0)` | Yellow/HVFHS |

**Grain for Gold:** `(dataset, year_month, PULocationID)` and `(dataset, year_month, DOLocationID)` — produce both pickup-zone and dropoff-zone aggregates.

---

## Request-to-pickup latency (HVFHS only)
```sql
DATEDIFF('minute', request_datetime, pickup_datetime)
```
**Pitfalls:** negative or > 60 min → filter. `on_scene_datetime` only populated for WAV trips.

---

## Shared ride metrics (HVFHS)
- `shared_request_flag` = passenger intention; includes unmatched requests.
- `shared_match_flag` = actual vehicle sharing.
- Use `shared_match_flag = 'Y'` for true shared-ride counts.
- Do NOT use FHV `SR_Flag` from Lyft bases for accurate shared counts (overcounts).

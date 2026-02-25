# Data Quality Checks

Prioritized rules for Bronze → Silver validation. Run at ingestion; surface violations as DQ event rows or a `dq_flags` bitmask column.

---

## Priority 1 — Hard filters (drop or quarantine row)

| # | Rule | Datasets | Condition to REJECT |
|---|------|----------|---------------------|
| 1 | Negative duration | All | `dropoff_datetime < pickup_datetime` |
| 2 | Zero/null pickup time | All | `pickup_datetime IS NULL` |
| 3 | Zero/null dropoff time | All (where available) | `dropoff_datetime IS NULL` (FHV pre-2017: accept NULL) |
| 4 | Negative fare | Yellow/Green/HVFHS | `fare_amount < 0` OR `base_passenger_fare < 0` |
| 5 | Negative distance | Yellow/Green/HVFHS | `trip_distance < 0` OR `trip_miles < 0` |
| 6 | Invalid zone ID | All | `PULocationID NOT IN (1..265)` or `DOLocationID NOT IN (1..265)` |
| 7 | Future timestamp | All | `pickup_datetime > CURRENT_TIMESTAMP` |

---

## Priority 2 — Soft flags (keep row, set flag, exclude from aggregates)

| # | Rule | Threshold | Datasets | Flag name |
|---|------|-----------|----------|-----------|
| 8 | Duration outlier high | > 1440 min (24 h) | All | `flag_duration_outlier` |
| 9 | Duration zero | = 0 min | All | `flag_zero_duration` |
| 10 | Distance zero with duration | `trip_distance = 0` AND `duration > 0` | Yellow/Green/HVFHS | `flag_zero_distance` |
| 11 | Speed outlier | > 60 mph | Yellow/Green/HVFHS | `flag_speed_outlier` |
| 12 | Distance outlier | > 100 miles | Yellow/Green/HVFHS | `flag_distance_outlier` |
| 13 | Passenger count zero/null | `passenger_count <= 0` | Yellow/Green | `flag_bad_passenger_count` |
| 14 | Passenger count high | > 9 | Yellow/Green | `flag_bad_passenger_count` |
| 15 | Cash tip nonzero | `payment_type = 2` AND `tip_amount > 0` | Yellow/Green | `flag_cash_tip_anomaly` |
| 16 | Store-and-forward | `store_and_fwd_flag = 'Y'` | Yellow/Green | `flag_offline_record` |
| 17 | Total amount mismatch | `ABS(total_amount - reconstructed) > 0.10` | Yellow/Green | `flag_total_mismatch` |
| 18 | Negative tip | `tip_amount < 0` OR `tips < 0` | Yellow/Green/HVFHS | `flag_negative_tip` |
| 19 | Unknown rate code | `RatecodeID = 99` | Yellow/Green | `flag_unknown_rate` |
| 20 | Voided/no-charge trip | `payment_type IN (3, 6)` | Yellow/Green | `flag_voided_trip` — exclude from revenue |
| 21 | Negative request latency (HVFHS) | `pickup_datetime < request_datetime` | HVFHS | `flag_bad_request_time` |
| 22 | Extreme request latency (HVFHS) | `DATEDIFF('min', request_datetime, pickup_datetime) > 60` | HVFHS | `flag_long_request_latency` |

---

## Priority 3 — Completeness / referential checks

| # | Rule | Notes |
|---|------|-------|
| 23 | Missing zone → unknown | `PULocationID IN (264, 265)` — valid but unmappable; track % per file |
| 24 | FHV location coverage | Pre-2017 FHV: expect ~100% null `DOlocationID`; post-2017: >95% filled expected |
| 25 | HVFHS base code valid | `hvfhs_license_num IN ('HV0002','HV0003','HV0004','HV0005')` |
| 26 | Monthly row count drift | Alert if monthly row count drops >20% vs same month prior year |
| 27 | CBD congestion fee presence | Expect `cbd_congestion_fee > 0` for Manhattan trips after Jan 5, 2025 |

---

## Revenue column reconstruction check (Yellow/Green)

```sql
ABS(
  total_amount
  - (fare_amount + extra + mta_tax + tip_amount + tolls_amount
     + improvement_surcharge + congestion_surcharge
     + COALESCE(airport_fee, 0) + COALESCE(cbd_congestion_fee, 0))
) > 0.10
```
Flag rows where difference > $0.10.

---

## Recommended Silver table contract

- Drop Priority 1 violations entirely.
- Retain Priority 2 flagged rows with `dq_flags` bitmask.
- Exclude flagged rows from KPI aggregations unless explicitly needed.
- Log DQ stats per file/partition in a `dq_audit` table: `(file, dataset, year_month, rule_id, violation_count)`.

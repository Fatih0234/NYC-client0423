# Engineering Notes

Partitioning, incremental load, and Gold layer design decisions.

---

## Partitioning strategy

### Bronze (raw ingest, Parquet)
- Partition by: `dataset` / `year` / `month`
- Path pattern: `bronze/{dataset}/year={YYYY}/month={MM}/`
- One file per source file; preserve original column names.
- Retain all rows including DQ violations (audit trail).

### Silver (cleaned, typed)
- Partition by: `dataset` / `year` / `month`
- Same path pattern; separate storage prefix.
- Standardized column names across datasets (see cross-dataset mapping in `schema_reference.md`).
- Add computed columns: `duration_min`, `speed_mph`, `dq_flags`.
- Cast all timestamps to UTC.

### Gold (aggregated KPIs)
- Partition by: `year` / `month`
- Path: `gold/zone_monthly/{year}/{month}/`
- No re-partitioning by zone (too many small files); filter in query.

---

## Incremental load

### Append-only model (recommended)
TLC files are **immutable monthly snapshots** — no updates within a file once published.
- Track ingested files in a **manifest table**: `(dataset, year, month, file_url, ingested_at, row_count, file_hash)`.
- On each run: check manifest → skip already-ingested files → download + ingest new only.
- Never overwrite existing Bronze partitions; write new files if re-ingesting after schema change.

### Publication lag
- TLC publishes on 6-month lag. Scheduler should check for new files monthly starting 2 months after period end (defensive).
- H1 (Jan–Jun): available by end of August → trigger Sept 1.
- H2 (Jul–Dec): available by end of February → trigger Mar 1.

### Backfill
- Yellow/Green: available from 2009.
- FHV: 2015 (no DO fields pre-mid-2017 — handle schema evolution in Silver).
- HVFHS: Feb 2019 onward.

---

## Schema evolution handling

| Change | Strategy |
|--------|----------|
| New columns added (e.g., `cbd_congestion_fee` 2025) | Bronze: store as-is (Parquet handles missing cols). Silver: COALESCE to NULL for older partitions. |
| FHV missing DO fields pre-2017 | Separate Silver transformation branch or NULL-fill with explicit `fhv_has_do` flag. |
| Timestamp field name differs by dataset | Normalize in Silver to `pickup_ts` / `dropoff_ts`. |
| HVFHS `trip_time` in seconds vs computed minutes | Convert to `duration_min = trip_time / 60.0` in Silver. |

---

## Gold grain design

### Primary grain: monthly × pickup zone
```
gold_zone_monthly (
  dataset         VARCHAR,   -- yellow | green | fhv | hvfhs
  year_month      DATE,      -- first day of month
  location_id     INT,       -- taxi zone
  direction       VARCHAR,   -- 'pickup' | 'dropoff'
  trip_count      BIGINT,
  total_revenue   DOUBLE,    -- NULL for FHV
  avg_fare        DOUBLE,    -- NULL for FHV
  avg_duration_min DOUBLE,
  avg_distance_mi DOUBLE,    -- NULL for FHV
  tip_rate_pct    DOUBLE,    -- CC trips only; NULL for FHV/HVFHS
  shared_match_pct DOUBLE,   -- HVFHS only
  airport_trip_count BIGINT
)
```
- Produce both pickup and dropoff direction rows (direction column).
- Stakeholder KPIs aggregated at `(year_month, location_id, direction)`.

### Secondary grain: monthly × dataset totals
- Roll-up of above; no location dimension. Used for executive dashboards.

### Exclusions from Gold
- Rows with Priority 1 DQ violations (already dropped in Silver).
- Priority 2 flagged rows: exclude from revenue/fare aggregates; include in trip count.
- `payment_type IN (3, 6)` (no-charge, voided) excluded from revenue aggregates.
- Cash trips (`payment_type = 2`) excluded from tip rate computation.

---

## Join reference tables

| Table | Key | Use |
|-------|-----|-----|
| `taxi_zone_lookup` | `LocationID` | Enrich with `Borough`, `Zone`, `service_zone` |
| `hvfhs_base_map` | `hvfhs_license_num` | Map to human-readable company name |
| `dq_audit` | `(dataset, year_month, rule_id)` | Monitor data quality trends |

---

## Compute / storage notes

- Prefer DuckDB or Spark depending on scale; single-month Yellow ≈ 3–5M rows, HVFHS ≈ 10–20M rows.
- Parquet compression: `zstd` level 3 for Bronze/Silver; `snappy` acceptable for Gold (random access).
- Column order in Parquet: put partition columns last to avoid full-file rewrites.
- Time zone: all source timestamps are **America/New_York (ET)**; store as UTC in Silver.

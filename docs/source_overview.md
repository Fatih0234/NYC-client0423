# TLC Source Overview

## Datasets

| Dataset | License class | Coverage start | Notes |
|---------|--------------|---------------|-------|
| Yellow taxi | Medallion | 2009 | All 5 boroughs street hail |
| Green taxi (LPEP) | SHL / Boro taxi | Aug 2013 | Above W110/E96 in Manhattan + boroughs only |
| FHV | Community livery, black car, limo | 2015 | Shared-ride flag added 2018; drop-off location added mid-2017 |
| HVFHS | High-volume (10k+ trips/day) | Feb 1, 2019 | Uber (HV0003), Lyft (HV0005), Via (HV0004), Juno (HV0002) |

## File cadence
- TLC publishes on a **6-month lag**: Jan–Jun available by end of August; Jul–Dec by end of February.
- Format: **Parquet** (TLC site) or CSV/JSON/XML (NYC Open Data portal).
- Each row = one trip.

## Download sources
- TLC site: `https://www1.nyc.gov/site/tlc/about/tlc-trip-record-data.page`
- Open Data portal: `https://opendata.cityofnewyork.us/` (supports Socrata API, column-level filtering before download)
- Taxi zone shapefile: `s3://nyc-tlc/misc/taxi_zones.zip`
- Taxi zone CSV lookup: `s3://nyc-tlc/misc/taxi+_zone_lookup.csv`

## Taxi zone IDs
- `PULocationID` / `DOLocationID`: integer 1–263, maps to taxi zone shapefile.
- Zones ≈ NYC Dept of City Planning Neighborhood Tabulation Areas.
- Special values: 264 = Unknown, 265 = N/A (not in lookup table — filter or null-map).
- Join: `taxi_zone_lookup.csv` → `LocationID`, `Borough`, `Zone`, `service_zone`.

## Key caveats (user guide)
- Trip data not created by TLC; TLC cannot guarantee accuracy.
- FHV before mid-2017: **no drop-off datetime or location**.
- FHV `SR_Flag`: Lyft **overcounts** shared trips (flags requested-but-unmatched pooled rides too).
- HVFHS `shared_request_flag` ≠ `shared_match_flag` — keep both.
- `store_and_fwd_flag = Y` (yellow/green): record was buffered offline before transmission — possible timestamp skew.
- `passenger_count` is driver-reported for yellow/green — unreliable; treat 0 as null.

## FHV base → company mapping
Join `dispatching_base_num` → `hvfhs_license_num`:
- HV0002 = Juno | HV0003 = Uber | HV0004 = Via | HV0005 = Lyft

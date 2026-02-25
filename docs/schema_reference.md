# Schema Reference

> Dict versions: March 18, 2025 (yellow, green, FHV, HVFHS).

---

## Yellow Taxi (`tpep_*`)

| Field | Type | Notes |
|-------|------|-------|
| `VendorID` | int | 1=CMT/LLC, 2=Curb Mobility, 6=Myle, 7=Helix |
| `tpep_pickup_datetime` | timestamp | Meter engaged |
| `tpep_dropoff_datetime` | timestamp | Meter disengaged |
| `passenger_count` | int | Driver-reported; 0 = treat as null |
| `trip_distance` | float | Miles, taximeter |
| `RatecodeID` | int | 1=Std, 2=JFK, 3=Newark, 4=Nassau/Westchester, 5=Negotiated, 6=Group, 99=Unknown |
| `store_and_fwd_flag` | char | Y/N — Y means buffered offline |
| `PULocationID` | int | Taxi zone 1–263 |
| `DOLocationID` | int | Taxi zone 1–263 |
| `payment_type` | int | 0=Flex, 1=Credit, 2=Cash, 3=No charge, 4=Dispute, 5=Unknown, 6=Voided |
| `fare_amount` | float | Time+distance meter fare |
| `extra` | float | Misc surcharges (rush hour $0.50, overnight $0.50) |
| `mta_tax` | float | $0.50 fixed |
| `tip_amount` | float | **Credit card tips only** — cash tips missing |
| `tolls_amount` | float | All tolls |
| `improvement_surcharge` | float | $0.30; began 2015 |
| `total_amount` | float | Excludes cash tips |
| `congestion_surcharge` | float | NYS congestion surcharge |
| `airport_fee` | float | LGA/JFK pickup only |
| `cbd_congestion_fee` | float | MTA Congestion Relief Zone; effective Jan 5, 2025 |

---

## Green Taxi (`lpep_*`)

Mostly identical to Yellow. Differences:

| Field | vs. Yellow |
|-------|-----------|
| `lpep_pickup_datetime` / `lpep_dropoff_datetime` | Same semantics, different prefix |
| `trip_type` | 1=Street-hail, 2=Dispatch (not in yellow) |
| `VendorID` | 1=CMT, 2=Curb, 6=Myle (no code 7 Helix) |
| No `airport_fee` column | (green taxis don't serve airports) |
| `cbd_congestion_fee` | Present; same Jan 5, 2025 effective date |

---

## FHV (`pickup_datetime`, community livery / black car, pre-2019 volume)

| Field | Type | Notes |
|-------|------|-------|
| `dispatching_base_num` | varchar | Join to base license; B0xxxx format |
| `pickup_datetime` | timestamp | |
| `dropOff_datetime` | timestamp | **Available only from mid-2017 onward** |
| `PUlocationID` | int | Taxi zone; **null before 2017** |
| `DOlocationID` | int | Taxi zone; **null before mid-2017** |
| `SR_Flag` | int | 1=shared, null=not shared. Lyft overcounts (see source_overview) |
| `Affiliated_base_number` | varchar | Base with which vehicle is affiliated |

> **No fare fields** in FHV. No distance field.

---

## HVFHS (Uber/Lyft/Via/Juno from Feb 1, 2019)

| Field | Type | Notes |
|-------|------|-------|
| `hvfhs_license_num` | varchar | HV0002=Juno, HV0003=Uber, HV0004=Via, HV0005=Lyft |
| `dispatching_base_num` | varchar | Base that dispatched |
| `originating_base_num` | varchar | Base that received original request |
| `request_datetime` | timestamp | Passenger request time |
| `on_scene_datetime` | timestamp | Driver arrived at pickup (WAV trips only) |
| `pickup_datetime` | timestamp | |
| `dropoff_datetime` | timestamp | |
| `PULocationID` | int | Taxi zone |
| `DOLocationID` | int | Taxi zone |
| `trip_miles` | float | Passenger trip miles |
| `trip_time` | int | Seconds for passenger trip |
| `base_passenger_fare` | float | Fare before tolls/tips/taxes/fees |
| `tolls` | float | All tolls |
| `bcf` | float | Black Car Fund |
| `sales_tax` | float | NYS sales tax |
| `congestion_surcharge` | float | NYS congestion surcharge |
| `airport_fee` | float | $2.50 per trip at LGA/EWR/JFK (pickup or dropoff) |
| `tips` | float | Total tips |
| `driver_pay` | float | Net driver pay (excl. tolls, tips, commissions) |
| `shared_request_flag` | char | Y/N — passenger agreed to shared ride |
| `shared_match_flag` | char | Y/N — vehicle actually shared |
| `access_a_ride_flag` | char | Y/N — MTA paratransit |
| `wav_request_flag` | char | Y/N — WAV requested |
| `wav_match_flag` | char | Y/N — trip occurred in WAV |
| `cbd_congestion_fee` | float | MTA Congestion Relief Zone; Jan 5, 2025+ |

---

## Cross-dataset field mapping

| Concept | Yellow | Green | FHV | HVFHS |
|---------|--------|-------|-----|-------|
| Pickup time | `tpep_pickup_datetime` | `lpep_pickup_datetime` | `pickup_datetime` | `pickup_datetime` |
| Dropoff time | `tpep_dropoff_datetime` | `lpep_dropoff_datetime` | `dropOff_datetime` | `dropoff_datetime` |
| Distance | `trip_distance` (mi) | `trip_distance` (mi) | — | `trip_miles` (mi) |
| Duration | computed | computed | computed | `trip_time` (sec) |
| Fare | `fare_amount` | `fare_amount` | — | `base_passenger_fare` |
| Tips | `tip_amount` (CC only) | `tip_amount` (CC only) | — | `tips` |
| Total | `total_amount` | `total_amount` | — | sum of components |
| Zone PU | `PULocationID` | `PULocationID` | `PUlocationID` | `PULocationID` |
| Zone DO | `DOLocationID` | `DOLocationID` | `DOlocationID` | `DOLocationID` |

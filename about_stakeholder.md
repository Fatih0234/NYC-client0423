# NYC Mobility Insights Team — Stakeholder Brief

## Client / Stakeholder
**Client:** NYC Mobility Insights Team (city operations + mobility analytics)  
**Context:** The team wants to use public NYC TLC trip record data to understand demand patterns, revenue drivers, and operational issues across the city.

---

## Business Goal (What success looks like)
Build an **automated analytics + dashboard system** that updates every month and clearly answers:
1) **Where demand is changing** (growth/decline by zone, time, service type)  
2) **What drives revenue** (fare components, tips, payment mix, trip characteristics)  
3) **Where congestion / operational issues are increasing** (longer durations, slower speeds, outliers)

The dashboard should be used by both **analysts** (deep dive) and **decision-makers** (high-level KPIs + trends).

---

## Key Questions They Want Answered
### Demand & Trend Detection
- Which pickup zones are growing or declining month-over-month (MoM)?
- How do patterns change by **hour of day** and **day of week**?
- Are changes concentrated in specific boroughs or corridors (PU→DO pairs)?

### Revenue & Customer Behavior
- How do **total amount**, **fare**, **tips**, and **surcharges** evolve over time?
- What is the **tips rate** (tips / total or tips / fare) by zone/time/service?
- How does **payment type mix** (cash/card/other) vary by zone and time?

### Operational Performance
- Where are trips taking longer than expected (duration up, speed down)?
- Which routes/zones show worsening travel times compared to baseline?
- Are airport trips behaving differently (volume, duration, total amount)?

---

## KPI Requirements (Must-have Metrics)
Provide KPIs with both **monthly values** and **rolling windows** (3 / 6 / 12 months):
- **Trips** (count)
- **Avg trip distance**
- **Avg trip duration**
- **Avg total amount** (and optionally breakdown: fare, tip, tolls, taxes, surcharges)
- **Tips rate**
- **Payment mix**
- **Airport trips share** (JFK/LGA/EWR where possible using zones)
- **Top corridors** (PU→DO pairs) by trips and by revenue

---

## Dashboard Requirements
### Usability
- A dashboard that is easy to navigate with:
  - **Executive overview** (top KPIs + trends)
  - **Hotspots** (pickup zones by hour)
  - **Trends & MoM changes** (winners/losers)
  - **Corridors & airports** (top routes + airport-focused view)

### Freshness / Automation
- New monthly data should be incorporated **within 30 minutes** after it lands.
- Data should be incremental (process the new month without rebuilding everything).

---

## Data Quality Expectations
The client expects basic trustworthiness checks and visibility into issues:
- Detect anomalies such as:
  - **0 or negative trip distance**
  - **negative totals / impossible fare breakdowns**
  - **pickup after dropoff** or unrealistic durations
  - sudden volume spikes/drops outside historical bounds
- Quality checks should block or flag bad data before it reaches “gold” tables.
- Provide a short **data quality summary** per monthly run.

---

## Deliverables
1) **Curated analytics model** (gold tables designed for BI and trends)
2) **Dashboard** (Metabase/Grafana/Superset) with the views described above
3) (Optional) **Anomaly alerting** (email/Slack/Discord) when a new month looks “off”

---

## Constraints / Assumptions
- Data source is **public NYC TLC trip record data** with monthly updates.
- The system should support iterative discovery early (ad-hoc analysis) and then harden into a repeatable pipeline.
- The solution should be maintainable: clear metric definitions, documented tables, and reproducible runs.
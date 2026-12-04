# Workflow

This document walks through what happens end-to-end when you run **Cab Booking & Trip Analysis**, from raw trip logs to interactive dashboards.

## Overview

<p align="center">
  <img width="100%" alt="workflow_diagram" src="docs/workflow_diagram.svg" />
</p>

## Step 1: Bronze (ingestion)

**Code:** `generate_cab_booking_dataset()` in `pipeline.py`

1. Instantiates 30 January 2026 NCR cab bookings (`CAB101`–`CAB130`) across 4 fleet tiers (`Sedan`: 9, `Mini`: 8, `SUV`: 8, `Auto`: 5).
2. Records pickup and drop-off NCR landmarks (Connaught Place, IGI Airport, Gurugram CyberHub, Noida Sec 18, Saket, Dwarka, etc.), including 3 missing `Pickup_Location` and 3 missing `Drop_Location` values.
3. Stores raw timestamps (`Pickup_Time`, `Drop_Time`), `Distance_Km`, and `Fare_INR` to `data/raw/bronze_cab_bookings.csv`.

## Step 2: Silver (validation)

**Code:** `validate_trip_records()` in `validation.py`

For every booking row:

1. **Fleet category check:** `Cab_Type` must belong to `["Sedan", "Mini", "SUV", "Auto"]`.
2. **Schema check:** `NaN` locations are converted to `None` so missing landmarks are tracked rather than dropped, while `TripBookingSchema` enforces `Distance_Km > 0` and `Fare_INR > 0`.
3. **Chronological check:** parses `Pickup_Time` and `Drop_Time` and verifies `Drop_Time > Pickup_Time`.
4. **Routing:** valid bookings flow into `data/validated/silver_cab_bookings.csv`; any corrupt rows are isolated in `quarantine_errors`.

```text
row ─▶ valid Cab_Type? ─▶ TripBookingSchema valid? ─▶ Drop_Time > Pickup_Time? ─▶ SILVER
          │ no                   │ no                        │ no
          └──────────────────────┴───────────────────────────┴──────────────────▶ QUARANTINE LOG
```

## Step 3: Gold (imputation & feature engineering)

**Code:** `LocationImputer` and `TripFeatureEngineer` in `transformers.py`

| Stage | Action |
|---|---|
| `LocationImputer.fit` | Audits missing counts (`Pickup_Location: 3`, `Drop_Location: 3`) |
| `LocationImputer.transform` | Imputes missing landmarks with `"Unknown"` so zero nulls remain |
| `TripFeatureEngineer.transform` | Parses timestamps and adds `Hour`, `Day`, `Month`, `Trip_Duration_Min`, `Time_Window`, and `Fare_Per_Km` |

Output: `data/gold/gold_cab_trips_analytics.csv` (30 rows × 14 columns, 0 missing values), plus `correlation_matrix.csv` and `fleet_summary.csv`.

## Step 4: Presentation & Dashboard Export

**Code:** `app.py` and `export_interactive_dashboard_html()` in `pipeline.py`

1. `pipeline.py` exports `Cab_Booking_Trip_Dashboard.html` — a standalone 2×2 interactive Plotly dashboard that opens directly in any browser.
2. `app.py` serves a 4-tab Streamlit application with sidebar filters for **Cab Type** and **Demand Time Window**:

| Tab | Visuals |
|---|---|
| 2×2 Analytics Dashboard | KPI cards, scatter plot, average fare bar chart, duration histogram, timeline |
| Correlation & Demand Windows | Annotated 4×4 correlation heatmap, commute window bar chart |
| Fleet Tier Comparison | Fleet-share donut chart, groupby summary dataframe |
| Clean Trip Store & Export | Sortable trip explorer, CSV download button |

## Running the workflow

| Goal | Command |
|---|---|
| Build Bronze → Silver → Gold layers & HTML dashboard | `python3 pipeline.py` |
| Launch the interactive Streamlit web app | `streamlit run app.py` |
| Explore the step-by-step notebook | `jupyter notebook cab_booking_analysis.ipynb` |

## Record counts at a glance

| Stage | Rows | Columns | Missing Values |
|---|---:|---:|---:|
| Bronze | 30 | 8 | 6 |
| Silver | 30 | 8 | 6 |
| Gold | 30 | 14 | 0 |

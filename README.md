# 🚕 Cab Booking & Trip Analysis

**An end-to-end ride-hailing analytics engine that validates cab booking records, imputes missing locations, engineers temporal trip features, and serves interactive fleet insights.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B?logo=streamlit&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Analytics-150458?logo=pandas&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-Validation-E92063)
![Plotly](https://img.shields.io/badge/Plotly-Dashboard-3F4F75?logo=plotly&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-EDA-11557C)

> Capstone Project · Department of Artificial Intelligence & Data Science · K.R. Mangalam University · 2026

---

## 📌 Overview

Urban ride-hailing trip logs are frequently incomplete. GPS drop-offs or pickup landmarks go unrecorded, raw timestamps hide peak commute patterns, and fare efficiency varies widely across fleet tiers. Dashboards built directly on uncleaned logs inherit silent data-quality bugs.

**Cab Booking & Trip Analysis** solves this through a layered **Medallion architecture** (Bronze → Silver → Gold → Serve):

1. **Bronze:** ingest raw NCR cab booking records (30 trips `CAB101`–`CAB130` across 4 cab tiers with simulated missing pickup and drop-off locations).
2. **Silver:** validate every trip with **Pydantic** schema contracts (`TripBookingSchema`), fleet category checks, fare/distance bounds, and chronological `Drop_Time > Pickup_Time` verification.
3. **Gold:** impute missing pickup and drop-off locations via `LocationImputer` (`"Unknown"`) and engineer temporal & efficiency metrics (`Hour`, `Day`, `Month`, `Trip_Duration_Min`, `Time_Window`, `Fare_Per_Km`) via `TripFeatureEngineer`.
4. **Serve:** explore fleet performance in a **4-tab Streamlit + Plotly web app**, a standalone **2×2 interactive HTML dashboard** (`Cab_Booking_Trip_Dashboard.html`), and a reproducible **Jupyter Notebook** (`cab_booking_analysis.ipynb`).

> **Note on data:** the 30-record NCR ride-hailing dataset is generated deterministically in `pipeline.py` so the entire pipeline and dashboard run locally with zero external downloads.

---

## ✨ Key Features

| Feature | What it does |
|---|---|
| 🏛️ **Medallion pipeline** | Raw → validated → feature-engineered CSV layers orchestrated by `pipeline.py` |
| 🧪 **Schema & temporal checks** | Pydantic `TripBookingSchema` enforces valid cab tiers, positive distance/fare bounds, and `Drop_Time > Pickup_Time` |
| 📍 **Missing-location imputation** | `LocationImputer` audits and fills 3 missing `Pickup_Location` and 3 missing `Drop_Location` entries with `"Unknown"` |
| ⏱️ **Temporal feature engineering** | `TripFeatureEngineer` extracts pickup `Hour`, `Day`, `Month`, `Trip_Duration_Min`, commute `Time_Window`, and `Fare_Per_Km` |
| 🔥 **Correlation & groupby EDA** | Quantifies linear relationships (`r = 0.99` distance–duration, `r = 0.97` distance–fare) and per-tier fleet economics |
| 📊 **Interactive dashboards** | 4-tab Streamlit app (`app.py`) + standalone 2×2 Plotly HTML export (`Cab_Booking_Trip_Dashboard.html`) |

---

## 🏗️ Architecture

<p align="center">
  <img width="100%" alt="workflow_diagram" src="docs/workflow_diagram.svg" />
</p>

| Layer | Path | Rows × Cols | Responsibility |
|---|---|---|---|
| Bronze | `data/raw/bronze_cab_bookings.csv` | 30 × 8 | Raw NCR cab booking records with 6 missing location entries |
| Silver | `data/validated/silver_cab_bookings.csv` | 30 × 8 | Records passing Pydantic schema and chronological timestamp validation (0 quarantined) |
| Gold | `data/gold/gold_cab_trips_analytics.csv` | 30 × 14 | Imputed locations + engineered temporal & fare-efficiency features (0 missing values) |

### Chronological & schema check

Every booking must satisfy physical and temporal constraints before entering the Silver store:

```text
Trip_Duration_Min = (Drop_Time − Pickup_Time) / 60  >  0
Distance_Km ∈ (0, 500]   ·   Fare_INR ∈ (0, 20000]   ·   Cab_Type ∈ {Sedan, Mini, SUV, Auto}
```

### Engineered features

| Feature | Formula / Rule | Meaning |
|---|---|---|
| `Hour` | `Pickup_Time.dt.hour` | Pickup hour of day (0–23) for commute-peak analysis |
| `Day` | `Pickup_Time.dt.day_name()` | Day of week (`Monday`–`Sunday`) |
| `Month` | `Pickup_Time.dt.month_name()` | Calendar month (`January` 2026) |
| `Trip_Duration_Min` | `(Drop_Time − Pickup_Time) / 60` | Exact ride duration in minutes (range: `16.0`–`54.0` min, mean: `33.87` min) |
| `Time_Window` | `Hour` bins (`7–11`, `12–16`, `17–21`) | `Morning (7-11 AM)` · `Afternoon (12-4 PM)` · `Evening (5-9 PM)` |
| `Fare_Per_Km` | `Fare_INR / Distance_Km` | Unit ride pricing efficiency in INR per kilometre |

---

## 📊 Results

### Fleet tier summary

| Cab Type | Trips | Fleet Share | Avg Distance (km) | Avg Duration (min) | Avg Fare (₹) |
|---|---:|---:|---:|---:|---:|
| **SUV** | 8 | 26.7% | 21.59 | 48.62 | ₹686.88 |
| **Sedan** | 9 | 30.0% | 15.19 | 37.22 | ₹362.22 |
| **Mini** | 8 | 26.7% | 9.06 | 24.62 | ₹198.75 |
| **Auto** | 5 | 16.7% | 5.88 | 19.00 | ₹117.60 |
| **Overall / Total** | **30** | **100.0%** | **13.71** | **33.87** | **₹364.43** |

### Correlation & commute demand insights

<p align="center">
  <img width="100%" alt="Correlation Matrix and Demand Windows" src="docs/correlation_and_fleet.svg" />
</p>

- **Distance–Duration coupling (`r = 0.99`):** longer routes consistently require proportionally more travel time.
- **Distance–Fare & Duration–Fare coupling (`r = 0.97`):** distance and travel duration are the primary drivers of trip fare across tiers.
- **Peak commute concentration:** Morning (`12 trips`) and Evening (`10 trips`) windows account for **22 of the 30 bookings (73.3%)**.

---

## 🖥️ Dashboard

<p align="center">
  <img width="100%" alt="2x2 Cab Booking Analytics Dashboard" src="docs/dashboard_preview.svg" />
</p>

| Tab (`app.py`) | Contents |
|---|---|
| **📊 2×2 Analytics Dashboard** | Interactive scatter (Distance vs. Duration colored by Fare), average fare bar chart, duration histogram, and January 2026 timeline |
| **🔥 Correlation & Demand Windows** | Annotated correlation heatmap (`Distance_Km`, `Trip_Duration_Min`, `Fare_INR`, `Hour`) and commute-window volume chart |
| **🚕 Fleet Tier Comparison** | Donut chart of fleet share alongside aggregated cab-tier performance metrics |
| **💾 Clean Trip Store & Export** | Sortable Gold-layer trip explorer and one-click CSV download |

Sidebar filters for **Cab Type** and **Demand Time Window** dynamically update every KPI card and chart. You can also open [`Cab_Booking_Trip_Dashboard.html`](Cab_Booking_Trip_Dashboard.html) directly in any browser with zero server setup.

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or newer
- `pip`

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/muktideswal16-oss/capstone-cab-booking-and-trip-analysis-.git
cd capstone-cab-booking-and-trip-analysis-

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
.\venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

### Run

```bash
# Build Bronze -> Silver -> Gold data layers and export standalone HTML dashboard
python3 pipeline.py

# Launch the interactive Streamlit web application
streamlit run app.py
```

> The Streamlit dashboard runs `pipeline.py` automatically on first launch if `data/gold/gold_cab_trips_analytics.csv` is missing, and opens at `http://localhost:8501`.

---

## 📁 Project Structure

```text
capstone-cab-booking-and-trip-analysis-/
├── app.py                              # 4-tab Streamlit + Plotly interactive web app
├── pipeline.py                         # Medallion ETL + standalone HTML dashboard exporter
├── validation.py                       # Pydantic schema + chronological trip checks
├── transformers.py                     # LocationImputer & TripFeatureEngineer
├── cab_booking_analysis.ipynb          # Step-by-step 8-part Jupyter Notebook
├── Cab_Booking_Trip_Dashboard.html     # Standalone interactive 2×2 Plotly dashboard
├── Cab_Booking_and_Trip_Analysis.pdf   # Full analytical project report (14 pages)
├── requirements.txt                    # Python dependencies
├── Project_Structure.md                # Detailed module & file breakdown
├── Workflow.md                         # End-to-end data pipeline walkthrough
├── Screenshots.md                      # Dashboard & source-code visual previews
├── docs/                               # SVG workflow diagram, charts & code snapshots
└── data/                               # Generated locally: raw/ validated/ gold/
```

---

## 🧰 Tech Stack

| Tool | Role |
|---|---|
| **Python 3** | Core language for ETL orchestration and analytics |
| **Pandas / NumPy** | Data manipulation, datetime parsing, correlation, and groupby aggregations |
| **Pydantic** | Schema contracts and boundary validation (`TripBookingSchema`) |
| **scikit-learn** | Transformer interface (`BaseEstimator`, `TransformerMixin`) |
| **Plotly** | Interactive 2×2 subplot dashboard and standalone HTML export |
| **Matplotlib** | Exploratory correlation matrix visualization |
| **Streamlit** | Interactive multi-tab analytics web application |

---

## 📖 Data Dictionary (Gold layer)

| Column | Type | Notes |
|---|---|---|
| `Booking_ID` | string | Unique trip identifier (`CAB101`–`CAB130`) |
| `Cab_Type` | categorical | Fleet tier: `Sedan`, `Mini`, `SUV`, or `Auto` |
| `Pickup_Location` | string | NCR pickup landmark (`"Unknown"` where imputed) |
| `Drop_Location` | string | NCR drop-off landmark (`"Unknown"` where imputed) |
| `Pickup_Time` | datetime | Trip start timestamp (`YYYY-MM-DD HH:MM`) |
| `Drop_Time` | datetime | Trip completion timestamp (`YYYY-MM-DD HH:MM`) |
| `Distance_Km` | float | Trip distance in kilometres (`4.8`–`25.4` km) |
| `Fare_INR` | float | Total fare charged in Indian Rupees (`₹95`–`₹790`) |
| `Hour` | int | *Engineered* — pickup hour of day (`7`–`21`) |
| `Day` | string | *Engineered* — weekday name |
| `Month` | string | *Engineered* — month name (`January`) |
| `Trip_Duration_Min` | float | *Engineered* — trip duration in minutes (`16.0`–`54.0`) |
| `Time_Window` | categorical | *Engineered* — `Morning`, `Afternoon`, or `Evening` commute window |
| `Fare_Per_Km` | float | *Engineered* — fare efficiency rate (`INR / km`) |

---

## ⚠️ Known Limitations

- **Sample dataset size (`n = 30`).** Because this capstone study models 30 January 2026 sample bookings across Delhi-NCR, findings illustrate the analytical workflow and should not be generalized to city-wide ride-hailing operations without a larger multi-month log.
- **Categorical `"Unknown"` imputation.** The 3 missing `Pickup_Location` and 3 missing `Drop_Location` values are imputed with `"Unknown"` to preserve fare and duration records without inventing synthetic landmarks.
- **Single-month observation window.** All bookings span January 2026, so seasonal weather or festival surge effects are outside the current scope.

---

## 🔮 Future Scope

- Live ingestion from public ride-hailing datasets (NYC TLC / Uber Movement / Ola open logs)
- Geospatial route mapping with **Folium / Mapbox** pickup-to-drop heatmaps
- Dynamic surge-fare regression model (`RandomForestRegressor` / `XGBoost`) served inside Streamlit
- Containerized cloud deployment via **Streamlit Community Cloud** and **Docker**

---

## 👤 Author

**Mukti Deswal** · Roll No: `2601060117`  
BCA (AI & Data Science) · K.R. Mangalam University  
[GitHub](https://github.com/muktideswal16-oss) · [LinkedIn](https://www.linkedin.com/in/mukti-deswal-597907266/) · [Email](mailto:muktideswal16@gmail.com)

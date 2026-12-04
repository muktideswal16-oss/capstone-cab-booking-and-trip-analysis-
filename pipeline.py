import json
import os
import pandas as pd
from validation import validate_trip_records
from transformers import LocationImputer, TripFeatureEngineer


def generate_cab_booking_dataset() -> pd.DataFrame:
    """Creates the 30-record NCR cab booking dataset across 4 fleet tiers."""
    data = {
        "Booking_ID": [f"CAB{101 + i}" for i in range(30)],
        "Cab_Type": [
            "Sedan", "Mini", "SUV", "Mini", "Sedan", "SUV",
            "Auto", "Sedan", "Mini", "SUV", "Auto", "Sedan",
            "Mini", "SUV", "Sedan", "Auto", "Mini", "Sedan",
            "SUV", "Mini", "Auto", "Sedan", "SUV", "Mini",
            "Sedan", "Auto", "SUV", "Mini", "Sedan", "SUV",
        ],
        "Pickup_Location": [
            "Connaught Place", "Saket", None, "Dwarka", "Noida Sec 18", "Gurugram CyberHub",
            "Lajpat Nagar", "Karol Bagh", "Rohini", None, "Vasant Kunj", "Connaught Place",
            "Saket", "Gurugram CyberHub", "Noida Sec 18", "Lajpat Nagar", "Dwarka", None,
            "Vasant Kunj", "Rohini", "Karol Bagh", "Connaught Place", "Noida Sec 18", "Saket",
            "Gurugram CyberHub", "Lajpat Nagar", "Dwarka", "Rohini", "Vasant Kunj", "Connaught Place",
        ],
        "Drop_Location": [
            "IGI Airport", "Nehru Place", "Connaught Place", None, "Indirapuram", "IGI Airport",
            "AIIMS", "Rajouri Garden", "Pitampura", "Noida Sec 62", "Saket", "Gurugram CyberHub",
            None, "Connaught Place", "AIIMS", "Nehru Place", "IGI Airport", "Karol Bagh",
            "Noida Sec 18", "Pitampura", "Connaught Place", "IGI Airport", "Saket", "Lajpat Nagar",
            "Dwarka", "AIIMS", None, "Rajouri Garden", "IGI Airport", "Noida Sec 62",
        ],
        "Pickup_Time": [
            "2026-01-02 08:15", "2026-01-03 09:30", "2026-01-04 18:10", "2026-01-05 14:20",
            "2026-01-06 07:45", "2026-01-07 19:00", "2026-01-08 11:10", "2026-01-09 16:40",
            "2026-01-10 10:05", "2026-01-11 20:15", "2026-01-12 13:25", "2026-01-13 08:50",
            "2026-01-14 17:30", "2026-01-15 21:00", "2026-01-16 09:15", "2026-01-17 12:40",
            "2026-01-18 15:10", "2026-01-19 18:45", "2026-01-20 07:30", "2026-01-21 10:50",
            "2026-01-22 14:05", "2026-01-23 19:20", "2026-01-24 08:40", "2026-01-25 11:55",
            "2026-01-26 17:15", "2026-01-27 13:10", "2026-01-28 20:30", "2026-01-29 09:45",
            "2026-01-30 16:20", "2026-01-31 18:00",
        ],
        "Drop_Time": [
            "2026-01-02 08:57", "2026-01-03 09:52", "2026-01-04 18:48", "2026-01-05 14:49",
            "2026-01-06 08:13", "2026-01-07 19:46", "2026-01-08 11:28", "2026-01-09 17:14",
            "2026-01-10 10:26", "2026-01-11 21:07", "2026-01-12 13:45", "2026-01-13 09:34",
            "2026-01-14 17:58", "2026-01-15 21:50", "2026-01-16 09:47", "2026-01-17 12:56",
            "2026-01-18 15:41", "2026-01-19 19:17", "2026-01-20 08:22", "2026-01-21 11:12",
            "2026-01-22 14:27", "2026-01-23 20:04", "2026-01-24 09:34", "2026-01-25 12:15",
            "2026-01-26 17:55", "2026-01-27 13:29", "2026-01-28 21:18", "2026-01-29 10:09",
            "2026-01-30 16:59", "2026-01-31 18:49",
        ],
        "Distance_Km": [
            18.5, 8.2, 14.0, 11.4, 10.6, 21.0, 5.4, 12.8, 7.5, 24.5,
            6.2, 19.2, 10.5, 23.0, 13.4, 4.8, 12.0, 11.8, 22.5, 7.8,
            7.2, 18.8, 25.4, 6.5, 16.4, 5.8, 20.5, 8.6, 15.2, 21.8,
        ],
        "Fare_INR": [
            420, 185, 490, 240, 265, 680, 110, 310, 170, 760,
            125, 450, 225, 720, 330, 95, 255, 290, 710, 175,
            140, 440, 790, 150, 390, 118, 650, 190, 365, 695,
        ],
    }
    return pd.DataFrame(data)


def export_interactive_dashboard_html(gold_df: pd.DataFrame, output_path: str = "Cab_Booking_Trip_Dashboard.html") -> None:
    """Exports the 2x2 interactive Plotly dashboard as a standalone HTML file."""
    try:
        import plotly.graph_objects as go
        from plotly.subplots import make_subplots

        cab_fare = gold_df.groupby("Cab_Type")["Fare_INR"].mean().sort_values().reset_index()
        date_summary = gold_df.sort_values("Pickup_Time")

        fig = make_subplots(
            rows=2,
            cols=2,
            subplot_titles=(
                "Trip Duration Rises with Distance",
                "Average Fare by Cab Type",
                "Distribution of Trip Durations",
                "Trip Duration Across Booking Dates",
            ),
            vertical_spacing=0.16,
            horizontal_spacing=0.12,
        )

        fig.add_trace(
            go.Scatter(
                x=gold_df["Distance_Km"],
                y=gold_df["Trip_Duration_Min"],
                mode="markers",
                marker=dict(
                    size=11,
                    color=gold_df["Fare_INR"],
                    colorscale="Plasma",
                    showscale=True,
                    colorbar=dict(title="Fare (INR)"),
                ),
                name="Trips",
                customdata=gold_df[["Booking_ID", "Cab_Type", "Fare_INR"]],
                hovertemplate=(
                    "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                    "Distance: %{x} km<br>Duration: %{y} min<br>"
                    "Fare: INR %{customdata[2]}<extra></extra>"
                ),
            ),
            row=1,
            col=1,
        )

        fig.add_trace(
            go.Bar(
                x=cab_fare["Cab_Type"],
                y=cab_fare["Fare_INR"],
                text=cab_fare["Fare_INR"].round(1),
                textposition="outside",
                name="Average Fare",
                hovertemplate="Cab Type: %{x}<br>Avg Fare: INR %{y:.2f}<extra></extra>",
            ),
            row=1,
            col=2,
        )

        fig.add_trace(
            go.Histogram(
                x=gold_df["Trip_Duration_Min"],
                nbinsx=6,
                name="Duration Distribution",
                hovertemplate="Duration: %{x} min<br>Trips: %{y}<extra></extra>",
            ),
            row=2,
            col=1,
        )

        fig.add_trace(
            go.Scatter(
                x=date_summary["Pickup_Time"],
                y=date_summary["Trip_Duration_Min"],
                mode="lines+markers",
                name="Trip Duration",
                marker=dict(size=8),
                hovertemplate="Date: %{x|%d %b %Y}<br>Duration: %{y} min<extra></extra>",
            ),
            row=2,
            col=2,
        )

        fig.update_xaxes(title_text="Distance (km)", row=1, col=1)
        fig.update_yaxes(title_text="Trip Duration (min)", row=1, col=1)
        fig.update_xaxes(title_text="Cab Type", row=1, col=2)
        fig.update_yaxes(title_text="Average Fare (INR)", row=1, col=2)
        fig.update_xaxes(title_text="Trip Duration (min)", row=2, col=1)
        fig.update_yaxes(title_text="Number of Trips", row=2, col=1)
        fig.update_xaxes(title_text="Booking Date", row=2, col=2)
        fig.update_yaxes(title_text="Trip Duration (min)", row=2, col=2)

        fig.update_layout(
            title=dict(text="CAB BOOKING & TRIP ANALYTICS DASHBOARD", x=0.5, font=dict(size=20)),
            height=850,
            width=1200,
            template="plotly_white",
            showlegend=True,
            hovermode="closest",
        )
        fig.write_html(output_path, include_plotlyjs="cdn")
    except ImportError:
        # Lightweight Plotly.js fallback when plotly package is not installed locally
        cab_fare = gold_df.groupby("Cab_Type")["Fare_INR"].mean().sort_values().round(2).to_dict()
        date_df = gold_df.sort_values("Pickup_Time")
        payload = {
            "dist": gold_df["Distance_Km"].tolist(),
            "dur": gold_df["Trip_Duration_Min"].tolist(),
            "fare": gold_df["Fare_INR"].tolist(),
            "id": gold_df["Booking_ID"].tolist(),
            "cab": gold_df["Cab_Type"].tolist(),
            "cab_names": list(cab_fare.keys()),
            "cab_fares": list(cab_fare.values()),
            "dates": date_df["Pickup_Time"].dt.strftime("%Y-%m-%d %H:%M").tolist(),
            "date_dur": date_df["Trip_Duration_Min"].tolist(),
        }
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Cab Booking & Trip Analytics Dashboard</title>
  <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
  <style>
    body {{ font-family: Inter, -apple-system, sans-serif; background: #f8fafc; margin: 0; padding: 24px; }}
    .wrap {{ max-width: 1240px; margin: 0 auto; background: #fff; border-radius: 14px; box-shadow: 0 8px 24px rgba(15,23,42,0.08); padding: 20px; }}
  </style>
</head>
<body>
  <div class="wrap"><div id="dashboard"></div></div>
  <script>
    const d = {json.dumps(payload)};
    const traces = [
      {{
        type: "scatter", mode: "markers", x: d.dist, y: d.dur, name: "Trips",
        text: d.id.map((id, i) => `<b>${{id}}</b> (${{d.cab[i]}})<br>Fare: INR ${{d.fare[i]}}`),
        hovertemplate: "%{{text}}<br>Distance: %{{x}} km<br>Duration: %{{y}} min<extra></extra>",
        marker: {{ size: 11, color: d.fare, colorscale: "Plasma", showscale: true, colorbar: {{ title: "Fare (INR)", len: 0.42, y: 0.8 }} }},
        xaxis: "x", yaxis: "y"
      }},
      {{
        type: "bar", x: d.cab_names, y: d.cab_fares, name: "Average Fare",
        text: d.cab_fares.map(v => "₹" + v.toFixed(1)), textposition: "outside",
        marker: {{ color: ["#0ea5e9", "#6366f1", "#1e3a8a", "#d97706"] }},
        xaxis: "x2", yaxis: "y2"
      }},
      {{
        type: "histogram", x: d.dur, nbinsx: 6, name: "Duration Distribution",
        marker: {{ color: "#10b981", line: {{ color: "#047857", width: 1 }} }},
        xaxis: "x3", yaxis: "y3"
      }},
      {{
        type: "scatter", mode: "lines+markers", x: d.dates, y: d.date_dur, name: "Trip Duration",
        marker: {{ size: 8, color: "#7c3aed" }}, line: {{ color: "#7c3aed", width: 2 }},
        xaxis: "x4", yaxis: "y4"
      }}
    ];
    const layout = {{
      title: {{ text: "<b>CAB BOOKING & TRIP ANALYTICS DASHBOARD</b>", x: 0.5, font: {{ size: 20 }} }},
      height: 850, template: "plotly_white",
      grid: {{ rows: 2, columns: 2, pattern: "independent", roworder: "top to bottom" }},
      annotations: [
        {{ text: "<b>Trip Duration Rises with Distance</b>", x: 0.22, y: 1.04, xref: "paper", yref: "paper", showarrow: false, font: {{ size: 15 }} }},
        {{ text: "<b>Average Fare by Cab Type</b>", x: 0.78, y: 1.04, xref: "paper", yref: "paper", showarrow: false, font: {{ size: 15 }} }},
        {{ text: "<b>Distribution of Trip Durations</b>", x: 0.22, y: 0.46, xref: "paper", yref: "paper", showarrow: false, font: {{ size: 15 }} }},
        {{ text: "<b>Trip Duration Across Booking Dates</b>", x: 0.78, y: 0.46, xref: "paper", yref: "paper", showarrow: false, font: {{ size: 15 }} }}
      ],
      xaxis: {{ title: "Distance (km)" }}, yaxis: {{ title: "Trip Duration (min)" }},
      xaxis2: {{ title: "Cab Type" }}, yaxis2: {{ title: "Average Fare (INR)", range: [0, 820] }},
      xaxis3: {{ title: "Trip Duration (min)" }}, yaxis3: {{ title: "Number of Trips" }},
      xaxis4: {{ title: "Booking Date" }}, yaxis4: {{ title: "Trip Duration (min)" }}
    }};
    Plotly.newPlot("dashboard", traces, layout, {{ responsive: true }});
  </script>
</body>
</html>
"""
        with open(output_path, "w", encoding="utf-8") as fh:
            fh.write(html)


def run_pipeline() -> pd.DataFrame:
    """Executes Bronze -> Silver -> Gold cab analytics pipeline and exports summary artifacts."""
    os.makedirs("data/raw", exist_ok=True)
    os.makedirs("data/validated", exist_ok=True)
    os.makedirs("data/gold", exist_ok=True)

    # 1. Bronze Layer: Raw Booking Ingestion
    raw_df = generate_cab_booking_dataset()
    raw_df.to_csv("data/raw/bronze_cab_bookings.csv", index=False)

    # 2. Silver Layer: Schema & Temporal Validation
    silver_df, quarantine_logs, missing_before = validate_trip_records(raw_df)
    silver_df.to_csv("data/validated/silver_cab_bookings.csv", index=False)

    # 3. Gold Layer: Missing-Location Imputation & Temporal Feature Engineering
    imputer = LocationImputer()
    engineer = TripFeatureEngineer()
    gold_df = engineer.fit_transform(imputer.fit_transform(silver_df))
    gold_df.to_csv("data/gold/gold_cab_trips_analytics.csv", index=False)

    # 4. Analytical Summaries (Correlation + Groupby Fleet Breakdown)
    correlation = gold_df[["Distance_Km", "Trip_Duration_Min", "Fare_INR", "Hour"]].corr().round(6)
    cab_summary = gold_df.groupby("Cab_Type").agg(
        Average_Distance=("Distance_Km", "mean"),
        Average_Duration=("Trip_Duration_Min", "mean"),
        Average_Fare=("Fare_INR", "mean"),
        Trip_Count=("Booking_ID", "count"),
    ).round(2)

    correlation.to_csv("data/gold/correlation_matrix.csv")
    cab_summary.to_csv("data/gold/fleet_summary.csv")

    # 5. Export Standalone Interactive Dashboard
    export_interactive_dashboard_html(gold_df, "Cab_Booking_Trip_Dashboard.html")

    print("Pipeline executed successfully.")
    print(f"Bronze: {len(raw_df)} rows | Silver: {len(silver_df)} rows ({len(quarantine_logs)} quarantined) | Gold: {len(gold_df)} rows x {gold_df.shape[1]} cols")
    print(f"Imputed missing locations: {missing_before}")
    print("\nFleet Summary:\n", cab_summary)
    print("\nCorrelation Matrix:\n", correlation.round(2))
    return gold_df


if __name__ == "__main__":
    run_pipeline()

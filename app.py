import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="Cab Booking & Trip Analytics",
    page_icon="🚕",
    layout="wide",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    gold_path = "data/gold/gold_cab_trips_analytics.csv"
    if not os.path.exists(gold_path):
        from pipeline import run_pipeline
        run_pipeline()
    df = pd.read_csv(gold_path)
    df["Pickup_Time"] = pd.to_datetime(df["Pickup_Time"])
    df["Drop_Time"] = pd.to_datetime(df["Drop_Time"])
    return df


df = load_data()

st.title("🚕 Cab Booking & Trip Analytics Engine")
st.markdown(
    "End-to-end ride-hailing data validation, location imputation, temporal feature engineering, and interactive fleet analytics."
)

# Sidebar Filters
st.sidebar.header("Filter & Benchmark")
selected_cabs = st.sidebar.multiselect(
    "Select Cab Types",
    options=sorted(df["Cab_Type"].unique().tolist()),
    default=sorted(df["Cab_Type"].unique().tolist()),
)

selected_windows = st.sidebar.multiselect(
    "Demand Time Window",
    options=df["Time_Window"].unique().tolist(),
    default=df["Time_Window"].unique().tolist(),
)

filtered_df = df[
    df["Cab_Type"].isin(selected_cabs) & df["Time_Window"].isin(selected_windows)
]

# Top-level KPIs
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Trips Analyzed", f"{len(filtered_df):,}")
col2.metric("Imputed Locations", "6 (3 Pickup · 3 Drop)")
col3.metric(
    "Avg Trip Duration",
    f"{filtered_df['Trip_Duration_Min'].mean():.1f} min" if len(filtered_df) else "0.0 min",
)
col4.metric(
    "Avg Trip Fare",
    f"₹{filtered_df['Fare_INR'].mean():.1f}" if len(filtered_df) else "₹0.0",
)

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 2×2 Analytics Dashboard",
    "🔥 Correlation & Demand Windows",
    "🚕 Fleet Tier Comparison",
    "💾 Clean Trip Store & Export",
])

with tab1:
    st.subheader("Interactive 2×2 Trip & Fare Overview")
    cab_fare = filtered_df.groupby("Cab_Type")["Fare_INR"].mean().sort_values().reset_index()
    date_summary = filtered_df.sort_values("Pickup_Time")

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
            x=filtered_df["Distance_Km"],
            y=filtered_df["Trip_Duration_Min"],
            mode="markers",
            marker=dict(
                size=11,
                color=filtered_df["Fare_INR"],
                colorscale="Plasma",
                showscale=True,
                colorbar=dict(title="Fare (INR)"),
            ),
            name="Trips",
            customdata=filtered_df[["Booking_ID", "Cab_Type", "Fare_INR"]],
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
            x=filtered_df["Trip_Duration_Min"],
            nbinsx=6,
            name="Duration Distribution",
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
        ),
        row=2,
        col=2,
    )

    fig.update_layout(height=780, template="plotly_white", hovermode="closest")
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    col_a, col_b = st.columns(2)
    with col_a:
        st.subheader("Trip Metrics Correlation Matrix")
        corr = filtered_df[["Distance_Km", "Trip_Duration_Min", "Fare_INR", "Hour"]].corr().round(2)
        fig_corr = px.imshow(
            corr,
            text_auto=True,
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
        )
        st.plotly_chart(fig_corr, use_container_width=True)

    with col_b:
        st.subheader("Trip Volume by Demand Window")
        win_counts = (
            filtered_df.groupby("Time_Window")["Booking_ID"]
            .count()
            .reset_index(name="Trips")
        )
        fig_win = px.bar(
            win_counts,
            x="Time_Window",
            y="Trips",
            color="Time_Window",
            text="Trips",
            template="plotly_white",
        )
        fig_win.update_layout(showlegend=False)
        st.plotly_chart(fig_win, use_container_width=True)

with tab3:
    st.subheader("Fleet Share & Cab-Tier Performance Summary")
    col_pie, col_tbl = st.columns([1, 1.2])
    with col_pie:
        fig_pie = px.pie(
            filtered_df,
            names="Cab_Type",
            hole=0.5,
            title="Fleet Share by Cab Type",
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_tbl:
        cab_summary = (
            filtered_df.groupby("Cab_Type")
            .agg(
                Average_Distance=("Distance_Km", "mean"),
                Average_Duration=("Trip_Duration_Min", "mean"),
                Average_Fare=("Fare_INR", "mean"),
                Trip_Count=("Booking_ID", "count"),
            )
            .round(2)
        )
        st.dataframe(cab_summary, use_container_width=True)

with tab4:
    st.subheader("Cleaned & Feature-Engineered Trip Dataset")
    st.dataframe(
        filtered_df.sort_values(by="Pickup_Time"),
        use_container_width=True,
    )
    csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="📥 Download Clean Trip Analytics CSV",
        data=csv_bytes,
        file_name="gold_cab_trips_analytics.csv",
        mime="text/csv",
    )

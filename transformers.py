import numpy as np
import pandas as pd

try:
    from sklearn.base import BaseEstimator, TransformerMixin
except ImportError:
    class BaseEstimator:  # type: ignore[no-redef]
        pass

    class TransformerMixin:  # type: ignore[no-redef]
        def fit_transform(self, X, y=None):
            return self.fit(X, y).transform(X)


class LocationImputer(BaseEstimator, TransformerMixin):
    """Imputes missing pickup and drop locations with a standardized 'Unknown' token."""

    def __init__(self, fill_value: str = "Unknown", location_cols=None):
        self.fill_value = fill_value
        self.location_cols = location_cols or ["Pickup_Location", "Drop_Location"]
        self.imputed_counts_ = {}

    def fit(self, X: pd.DataFrame, y=None):
        for col in self.location_cols:
            self.imputed_counts_[col] = int(X[col].isna().sum())
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        df = X.copy()
        for col in self.location_cols:
            df[col] = df[col].fillna(self.fill_value)
        return df


class TripFeatureEngineer(BaseEstimator, TransformerMixin):
    """
    Extracts temporal attributes and trip efficiency metrics:
    1. Pickup Hour, Day name, and Month name
    2. Trip_Duration_Min in minutes
    3. Demand Time_Window (Morning, Afternoon, Evening)
    4. Fare_Per_Km rate (INR / km)
    """

    def fit(self, X: pd.DataFrame, y=None):
        return self

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        df = X.copy()

        df["Pickup_Time"] = pd.to_datetime(df["Pickup_Time"])
        df["Drop_Time"] = pd.to_datetime(df["Drop_Time"])

        df["Hour"] = df["Pickup_Time"].dt.hour
        df["Day"] = df["Pickup_Time"].dt.day_name()
        df["Month"] = df["Pickup_Time"].dt.month_name()

        df["Trip_Duration_Min"] = (
            (df["Drop_Time"] - df["Pickup_Time"]).dt.total_seconds() / 60.0
        ).round(2)

        # Demand window classification matching analytical report
        conditions = [
            df["Hour"].between(7, 11),
            df["Hour"].between(12, 16),
            df["Hour"].between(17, 21),
        ]
        choices = ["Morning (7-11 AM)", "Afternoon (12-4 PM)", "Evening (5-9 PM)"]
        df["Time_Window"] = np.select(conditions, choices, default="Off-Peak")

        df["Fare_Per_Km"] = (df["Fare_INR"] / df["Distance_Km"]).round(2)
        return df

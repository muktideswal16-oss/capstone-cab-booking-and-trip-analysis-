from datetime import datetime
from typing import Dict, List, Optional, Tuple
import pandas as pd
from pydantic import BaseModel, Field, ValidationError

VALID_CAB_TYPES = ["Sedan", "Mini", "SUV", "Auto"]


class TripBookingSchema(BaseModel):
    """Pydantic schema contract enforcing physical and temporal bounds on cab bookings."""
    Booking_ID: str
    Cab_Type: str
    Pickup_Location: Optional[str] = None
    Drop_Location: Optional[str] = None
    Pickup_Time: str
    Drop_Time: str
    Distance_Km: float = Field(..., gt=0, le=500)
    Fare_INR: float = Field(..., gt=0, le=20000)


def validate_trip_records(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[Dict[str, str]], Dict[str, int]]:
    """
    Validates raw cab booking records against schema bounds, valid fleet categories,
    and chronological pickup/drop timestamps. Missing locations are tracked and allowed
    through to the imputation stage.
    """
    valid_rows = []
    quarantine_errors: List[Dict[str, str]] = []

    missing_summary = {
        "Pickup_Location": int(df["Pickup_Location"].isna().sum()),
        "Drop_Location": int(df["Drop_Location"].isna().sum()),
    }

    for idx, row in df.iterrows():
        try:
            if row["Cab_Type"] not in VALID_CAB_TYPES:
                raise ValueError(f"Unsupported Cab_Type: {row['Cab_Type']}")

            # Convert pandas NaN to None so optional location fields pass schema validation
            item_dict = {k: (None if pd.isna(v) else v) for k, v in row.to_dict().items()}
            TripBookingSchema(**item_dict)

            # Temporal consistency check: Drop_Time must be strictly after Pickup_Time
            pickup_dt = datetime.strptime(str(item_dict["Pickup_Time"]), "%Y-%m-%d %H:%M")
            drop_dt = datetime.strptime(str(item_dict["Drop_Time"]), "%Y-%m-%d %H:%M")
            if drop_dt <= pickup_dt:
                quarantine_errors.append({
                    "Booking_ID": str(item_dict["Booking_ID"]),
                    "error": f"Non-positive trip duration: {item_dict['Pickup_Time']} -> {item_dict['Drop_Time']}",
                })
                continue

            valid_rows.append(item_dict)

        except (ValidationError, ValueError) as exc:
            quarantine_errors.append({
                "Booking_ID": str(row.get("Booking_ID", f"row_{idx}")),
                "error": str(exc),
            })

    return pd.DataFrame(valid_rows), quarantine_errors, missing_summary

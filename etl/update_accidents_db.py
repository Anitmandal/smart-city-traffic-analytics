
from pathlib import Path
import sys

import pandas as pd
from sqlalchemy import text

# Find the project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Add project root to Python import path
sys.path.insert(0, str(BASE_DIR))

# Import database engine
from database.db_config import engine


def update_accident_database():

    print("Reading new accident data...")

    # CSV file location
    csv_path = BASE_DIR / "data" / "accident_data.csv"

    # Check whether the file exists
    if not csv_path.exists():
        raise FileNotFoundError(f"File not found: {csv_path}")

    # Load CSV
    df = pd.read_csv(csv_path)

    # Required database columns
    required_columns = [
        "timestamp",
        "location_lat",
        "location_lon",
        "severity",
        "weather_type",
        "road_type",
        "description"
    ]

    # Validate columns
    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    if df.empty:
        raise ValueError("Accident CSV is empty.")

    # Keep only required columns
    df = df[required_columns].copy()

    # Convert timestamp
    df["timestamp"] = pd.to_datetime(
        df["timestamp"],
        errors="coerce"
    )

    if df["timestamp"].isna().any():
        raise ValueError("Invalid timestamps found in accident data.")

    print(f"Prepared {len(df)} accident records.")

    # Replace only accident records
    print("Updating accident database...")

    with engine.begin() as conn:

        conn.execute(
            text("DELETE FROM accident_records")
        )

        df.to_sql(
            "accident_records",
            con=conn,
            if_exists="append",
            index=False
        )

    print("\nAccident database updated successfully!")
    print("Total accident records:", len(df))

    print("\nUpdated severity distribution:")
    print(df["severity"].value_counts())


if __name__ == "__main__":
    update_accident_database()

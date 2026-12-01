
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

def generate_accidents():
    print("Generating improved synthetic accident data...")

    traffic = pd.read_csv(DATA_DIR / "traffic_data.csv")
    weather = pd.read_csv(DATA_DIR / "weather_data.csv")

    traffic["timestamp"] = pd.to_datetime(traffic["timestamp"])
    weather["timestamp"] = pd.to_datetime(weather["timestamp"])

    df = traffic.merge(
        weather[["timestamp", "weather_type"]],
        on="timestamp",
        how="inner"
    )

    if df.empty:
        raise ValueError("No matching traffic and weather records.")

    # Accidents are more likely during busy hours and poor weather
    weights = df["vehicle_count"].clip(lower=1).astype(float)

    peak = df["timestamp"].dt.hour.between(8, 10) | \
           df["timestamp"].dt.hour.between(17, 19)

    weights *= np.where(peak, 1.5, 1.0)
    weights *= np.where(
        df["weather_type"].isin(["Rain", "Fog", "Snow"]),
        1.35,
        1.0
    )

    # Generate approximately 10 accidents per day
    days = max(1, (df["timestamp"].max() - df["timestamp"].min()).days)
    number = days * 10

    selected = df.sample(
        n=number,
        replace=True,
        weights=weights,
        random_state=42
    ).reset_index(drop=True)

    rng = np.random.default_rng(42)

    # Recurring synthetic accident-prone locations
    center_lat, center_lon = 40.7128, -74.0060

    hotspots = [
        (0.000, 0.000),
        (0.012, -0.008),
        (-0.015, 0.010),
        (0.020, 0.015),
        (-0.010, -0.020)
    ]

    records = []

    for _, row in selected.iterrows():
        weather_type = row["weather_type"]

        if weather_type in ["Fog", "Snow"]:
            probabilities = [0.20, 0.35, 0.32, 0.13]
        elif weather_type == "Rain":
            probabilities = [0.45, 0.32, 0.18, 0.05]
        else:
            probabilities = [0.50, 0.32, 0.15, 0.03]

        severity = rng.choice(
            ["Minor", "Moderate", "Severe", "Fatal"],
            p=probabilities
        )

        segment = str(row["road_segment_name"])

        if "Highway" in segment:
            road_type = "Highway"
        else:
            road_type = rng.choice(["Intersection", "Residential"])

        offset = hotspots[rng.integers(0, len(hotspots))]

        lat = center_lat + offset[0] + rng.normal(0, 0.002)
        lon = center_lon + offset[1] + rng.normal(0, 0.002)

        description = (
            f"Accident reported on {road_type} "
            f"during {weather_type} conditions."
        )

        records.append([
            row["timestamp"],
            lat,
            lon,
            severity,
            weather_type,
            road_type,
            description
        ])

    result = pd.DataFrame(
        records,
        columns=[
            "timestamp",
            "location_lat",
            "location_lon",
            "severity",
            "weather_type",
            "road_type",
            "description"
        ]
    )

    output = DATA_DIR / "accident_data.csv"
    result.to_csv(output, index=False)

    print(f"Generated {len(result)} accident records.")
    print("\nSeverity distribution:")
    print(result["severity"].value_counts())
    print(f"\nSaved to: {output}")


if __name__ == "__main__":
    generate_accidents()

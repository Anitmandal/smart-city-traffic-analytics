
from pathlib import Path

import joblib
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing


class TrafficForecaster:

    def __init__(self):
        self.models = {}
        self.training_report = {}

    def train(self, df_traffic):

        required_columns = [
            "timestamp",
            "road_segment_name",
            "vehicle_count"
        ]

        missing_columns = [
            col for col in required_columns
            if col not in df_traffic.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        df = df_traffic[required_columns].copy()

        df["timestamp"] = pd.to_datetime(
            df["timestamp"], errors="coerce"
        )

        df["vehicle_count"] = pd.to_numeric(
            df["vehicle_count"], errors="coerce"
        )

        df = df.dropna(
            subset=["timestamp", "road_segment_name", "vehicle_count"]
        )

        self.models = {}
        self.training_report = {}

        print("Training Traffic Volume Forecaster...")

        for road, road_data in df.groupby("road_segment_name"):

            try:
                road_data = road_data.sort_values("timestamp")

                hourly_data = (
                    road_data
                    .set_index("timestamp")["vehicle_count"]
                    .resample("h")
                    .sum(min_count=1)
                )

                # Fill missing hourly observations
                hourly_data = hourly_data.interpolate(
                    method="time"
                ).ffill().bfill().fillna(0)

                hourly_data = hourly_data.clip(lower=0)

                # Require sufficient historical observations
                if len(hourly_data) < 3:
                    self.training_report[road] = (
                        "Skipped: insufficient data"
                    )
                    continue

                # Seasonal model when at least two daily cycles exist
                if len(hourly_data) >= 48:

                    try:
                        model = ExponentialSmoothing(
                            hourly_data,
                            seasonal_periods=24,
                            trend="add",
                            seasonal="add",
                            initialization_method="estimated"
                        ).fit()

                        self.training_report[road] = (
                            "Trained: Holt-Winters seasonal model"
                        )

                    except Exception:
                        model = ExponentialSmoothing(
                            hourly_data,
                            trend="add",
                            initialization_method="estimated"
                        ).fit()

                        self.training_report[road] = (
                            "Trained: non-seasonal fallback model"
                        )

                else:

                    model = ExponentialSmoothing(
                        hourly_data,
                        trend="add",
                        initialization_method="estimated"
                    ).fit()

                    self.training_report[road] = (
                        "Trained: non-seasonal model"
                    )

                self.models[road] = model

            except Exception as e:

                self.training_report[road] = (
                    f"Training failed: {str(e)}"
                )

        print(
            f"Successfully trained {len(self.models)} road models."
        )

        for road, status in self.training_report.items():
            print(f"{road}: {status}")

    def save_model(self, path="models/traffic_models.pkl"):

        model_path = Path(path).resolve()
        model_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        joblib.dump(self.models, model_path)

        print(f"Traffic models saved to {model_path}")

    def load_model(self, path="models/traffic_models.pkl"):

        model_path = Path(path).resolve()

        if not model_path.exists():
            raise FileNotFoundError(
                f"Traffic model file not found: {model_path}"
            )

        self.models = joblib.load(model_path)

        if not isinstance(self.models, dict):
            raise ValueError("Invalid traffic model file.")

    def forecast(self, road_segment, hours_ahead=24):

        if road_segment not in self.models:
            raise ValueError(
                f"No trained model found for road segment: {road_segment}"
            )

        if hours_ahead < 1:
            raise ValueError("hours_ahead must be at least 1.")

        model = self.models[road_segment]

        forecast_values = model.forecast(hours_ahead)

        # Vehicle counts cannot be negative
        forecast_values = forecast_values.clip(lower=0)

        return [
            max(0, float(value))
            for value in forecast_values
        ]

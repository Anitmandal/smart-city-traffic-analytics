
from pathlib import Path

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


class AccidentPredictor:

    def __init__(self):

        self.categorical_features = [
            "weather_type",
            "road_type"
        ]

        self.numeric_features = [
            "hour",
            "day_of_week",
            "location_lat",
            "location_lon"
        ]

        self.threshold = 0.50

        categorical_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore"))
        ])

        numeric_pipeline = Pipeline([
            ("imputer", SimpleImputer(strategy="median"))
        ])

        preprocessor = ColumnTransformer([
            ("categorical", categorical_pipeline,
             self.categorical_features),

            ("numeric", numeric_pipeline,
             self.numeric_features)
        ])

        self.model = Pipeline([
            ("preprocessor", preprocessor),

            ("classifier", RandomForestClassifier(
                n_estimators=300,
                class_weight="balanced_subsample",
                min_samples_leaf=2,
                random_state=42
            ))
        ])

    def preprocess_data(self, df_accidents, df_weather=None):

        print("Preparing accident training data...")

        df = df_accidents.copy()

        required = [
            "timestamp",
            "location_lat",
            "location_lon",
            "severity",
            "weather_type",
            "road_type"
        ]

        missing = [col for col in required if col not in df.columns]

        if missing:
            raise ValueError(f"Missing columns: {missing}")

        df["timestamp"] = pd.to_datetime(
            df["timestamp"], errors="coerce"
        )

        df["location_lat"] = pd.to_numeric(
            df["location_lat"], errors="coerce"
        )

        df["location_lon"] = pd.to_numeric(
            df["location_lon"], errors="coerce"
        )

        df["severity"] = (
            df["severity"].astype(str).str.strip().str.title()
        )

        df["is_severe"] = df["severity"].map({
            "Minor": 0,
            "Moderate": 0,
            "Severe": 1,
            "Fatal": 1
        })

        df = df.dropna(subset=[
            "timestamp",
            "location_lat",
            "location_lon",
            "is_severe"
        ])

        df["weather_type"] = (
            df["weather_type"].fillna("Unknown").astype(str).str.strip()
        )

        df["road_type"] = (
            df["road_type"].fillna("Unknown").astype(str).str.strip()
        )

        df["hour"] = df["timestamp"].dt.hour
        df["day_of_week"] = df["timestamp"].dt.dayofweek

        features = (
            self.categorical_features +
            self.numeric_features
        )

        X = df[features]
        y = df["is_severe"].astype(int)

        print(f"Usable accident records: {len(df)}")
        print("\nTarget distribution:")
        print(y.value_counts())

        return X, y

    def train(self, X, y):

        print("\nTraining Accident Severity Predictor...")

        if y.nunique() < 2 or y.value_counts().min() < 2:
            raise ValueError("Insufficient records in severity classes.")

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=42,
            stratify=y
        )

        self.model.fit(X_train, y_train)

        probabilities = self.model.predict_proba(X_test)[:, 1]

        print("\nThreshold Comparison")
        print("-" * 65)

        for threshold in [0.50, 0.40, 0.30, 0.20]:

            predictions = (
                probabilities >= threshold
            ).astype(int)

            precision = precision_score(
                y_test, predictions, zero_division=0
            )

            recall = recall_score(
                y_test, predictions, zero_division=0
            )

            f1 = f1_score(
                y_test, predictions, zero_division=0
            )

            balanced = balanced_accuracy_score(
                y_test, predictions
            )

            print(
                f"Threshold: {threshold:.2f} | "
                f"Precision: {precision:.3f} | "
                f"Recall: {recall:.3f} | "
                f"F1: {f1:.3f} | "
                f"Balanced Accuracy: {balanced:.3f}"
            )

        # Keep the default threshold at 0.50 for now
        predictions = (probabilities >= 0.50).astype(int)

        print("\nDefault Threshold: 0.50")
        print("Accuracy:", accuracy_score(y_test, predictions))

        print("\nClassification Report:")
        print(classification_report(
            y_test,
            predictions,
            labels=[0, 1],
            target_names=["Minor/Moderate", "Severe/Fatal"],
            zero_division=0
        ))

        print("Confusion Matrix:")
        print(confusion_matrix(
            y_test, predictions, labels=[0, 1]
        ))

    def save_model(self, path="models/accident_model.pkl"):

        model_path = Path(path).resolve()
        model_path.parent.mkdir(parents=True, exist_ok=True)

        joblib.dump({
            "model": self.model,
            "threshold": self.threshold
        }, model_path)

        print(f"Model saved to: {model_path}")

    def load_model(self, path="models/accident_model.pkl"):

        saved = joblib.load(Path(path).resolve())

        # Support both the new package and the previous pipeline
        if isinstance(saved, dict):
            self.model = saved["model"]
            self.threshold = saved.get("threshold", 0.50)
        else:
            self.model = saved
            self.threshold = 0.50

        print("Accident severity model loaded.")

    def predict_severity_prob(
        self,
        weather_type,
        road_type,
        hour,
        day_of_week,
        lat,
        lon
    ):

        input_data = pd.DataFrame([{
            "weather_type": weather_type,
            "road_type": road_type,
            "hour": hour,
            "day_of_week": day_of_week,
            "location_lat": lat,
            "location_lon": lon
        }])

        probabilities = self.model.predict_proba(input_data)[0]

        classes = list(self.model.classes_)
        severe_index = classes.index(1)

        return float(probabilities[severe_index])

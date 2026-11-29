import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os

class AccidentPredictor:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        # We need to map categorical features to numerical
        self.weather_mapping = {'Clear': 0, 'Rain': 1, 'Fog': 2, 'Snow': 3}
        self.road_mapping = {'Highway': 0, 'Intersection': 1, 'Residential': 2}
        
    def preprocess_data(self, df_accidents, df_weather):
        """
        Merge accident data with weather data to create features for training.
        For simplicity, we'll assume df_accidents already has weather_type as generated.
        In a real scenario, you'd join on timestamp.
        """
        df = df_accidents.copy()
        
        # We will predict whether an accident is Severe/Fatal (1) or Minor/Moderate (0)
        df['is_severe'] = df['severity'].apply(lambda x: 1 if x in ['Severe', 'Fatal'] else 0)
        
        # Map categorical variables
        df['weather_num'] = df['weather_type'].map(self.weather_mapping)
        df['road_num'] = df['road_type'].map(self.road_mapping)
        
        # Extract time features
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        
        features = ['weather_num', 'road_num', 'hour', 'day_of_week', 'location_lat', 'location_lon']
        target = 'is_severe'
        
        return df[features], df[target]

    def train(self, X, y):
        print("Training Accident Severity Predictor...")
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        self.model.fit(X_train, y_train)
        
        predictions = self.model.predict(X_test)
        print("Accuracy:", accuracy_score(y_test, predictions))
        print("Classification Report:\n", classification_report(y_test, predictions, zero_division=0))
        
    def save_model(self, path='models/accident_model.pkl'):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self.model, path)
        print(f"Model saved to {path}")
        
    def load_model(self, path='models/accident_model.pkl'):
        self.model = joblib.load(path)
        
    def predict_severity_prob(self, weather_type, road_type, hour, day_of_week, lat, lon):
        """Returns the probability of a severe accident given conditions."""
        w_num = self.weather_mapping.get(weather_type, 0)
        r_num = self.road_mapping.get(road_type, 0)
        
        # Create a dataframe for the input
        input_data = pd.DataFrame([[w_num, r_num, hour, day_of_week, lat, lon]], 
                                  columns=['weather_num', 'road_num', 'hour', 'day_of_week', 'location_lat', 'location_lon'])
        
        prob = self.model.predict_proba(input_data)[0][1] # Probability of class 1 (Severe)
        return prob

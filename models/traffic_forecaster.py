import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import joblib
import os

class TrafficForecaster:
    def __init__(self):
        self.models = {} # Store a model for each road segment
        
    def train(self, df_traffic):
        """
        Trains a forecasting model for each road segment.
        Expects df_traffic with 'timestamp', 'road_segment_name', 'vehicle_count'
        """
        print("Training Traffic Volume Forecaster...")
        df = df_traffic[['timestamp', 'road_segment_name', 'vehicle_count']].copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        road_segments = df['road_segment_name'].unique()
        
        for road in road_segments:
            road_data = df[df['road_segment_name'] == road].copy()
            # Aggregate by hour
            road_data.set_index('timestamp', inplace=True)
            road_data = road_data.resample('h').sum().fillna(0)
            
            # Simple Holt-Winters Exponential Smoothing (additive)
            # Assuming seasonality of 24 hours
            try:
                model = ExponentialSmoothing(
                    road_data['vehicle_count'], 
                    seasonal_periods=24, 
                    trend='add', 
                    seasonal='add',
                    initialization_method="estimated"
                ).fit()
                self.models[road] = model
            except Exception as e:
                print(f"Could not train model for {road}: {e}")
                
    def save_model(self, path='models/traffic_models.pkl'):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self.models, path)
        print(f"Traffic models saved to {path}")
        
    def load_model(self, path='models/traffic_models.pkl'):
        self.models = joblib.load(path)
        
    def forecast(self, road_segment, hours_ahead=24):
        """Forecasts traffic volume for the next `hours_ahead` hours."""
        if road_segment not in self.models:
            raise ValueError(f"No model found for road segment: {road_segment}")
            
        model = self.models[road_segment]
        forecast = model.forecast(hours_ahead)
        return forecast.tolist()

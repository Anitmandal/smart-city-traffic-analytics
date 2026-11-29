import sys
import os
import pandas as pd
from accident_predictor import AccidentPredictor
from traffic_forecaster import TrafficForecaster

# Add parent directory to path to import database config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_config import engine

def fetch_data():
    print("Fetching data from database...")
    df_accidents = pd.read_sql("SELECT * FROM accident_records", engine)
    df_weather = pd.read_sql("SELECT * FROM weather_conditions", engine)
    df_traffic = pd.read_sql("SELECT * FROM traffic_flow", engine)
    
    df_accidents['timestamp'] = pd.to_datetime(df_accidents['timestamp'])
    df_weather['timestamp'] = pd.to_datetime(df_weather['timestamp'])
    df_traffic['timestamp'] = pd.to_datetime(df_traffic['timestamp'])
    
    return df_accidents, df_weather, df_traffic

def main():
    try:
        df_accidents, df_weather, df_traffic = fetch_data()
    except Exception as e:
        print(f"Error fetching data: {e}")
        print("Make sure you have run etl/pipeline.py first.")
        return

    if df_accidents.empty or df_traffic.empty:
        print("No data found. Please run etl/pipeline.py.")
        return
        
    # Train Accident Predictor
    predictor = AccidentPredictor()
    X, y = predictor.preprocess_data(df_accidents, df_weather)
    predictor.train(X, y)
    predictor.save_model('models/accident_model.pkl')
    
    # Train Traffic Forecaster
    forecaster = TrafficForecaster()
    forecaster.train(df_traffic)
    forecaster.save_model('models/traffic_models.pkl')
    
    print("All models trained and saved successfully.")

if __name__ == "__main__":
    main()

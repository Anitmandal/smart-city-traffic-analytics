import sys
import os
import pandas as pd
from sqlalchemy import text

# Add parent directory to path to import database config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_config import engine

def init_db():
    print("Initializing database schema...")
    with open('database/schema.sql', 'r') as f:
        sql_script = f.read()
    
    with engine.connect() as conn:
        # Split by ; for multiple statements, basic parsing
        for statement in sql_script.split(';'):
            if statement.strip():
                conn.execute(text(statement))
        conn.commit()
    print("Schema initialized.")

def load_data():
    print("Loading data into database...")
    
    if not os.path.exists('data/weather_data.csv'):
        print("Data files not found. Please run etl/data_generator.py first.")
        return
        
    df_weather = pd.read_csv('data/weather_data.csv')
    df_weather['timestamp'] = pd.to_datetime(df_weather['timestamp'])
    df_weather.to_sql('weather_conditions', con=engine, if_exists='append', index=False)
    print(f"Loaded {len(df_weather)} weather records.")
    
    df_traffic = pd.read_csv('data/traffic_data.csv')
    df_traffic['timestamp'] = pd.to_datetime(df_traffic['timestamp'])
    df_traffic.to_sql('traffic_flow', con=engine, if_exists='append', index=False)
    print(f"Loaded {len(df_traffic)} traffic records.")
    
    df_accidents = pd.read_csv('data/accident_data.csv')
    df_accidents['timestamp'] = pd.to_datetime(df_accidents['timestamp'])
    df_accidents.to_sql('accident_records', con=engine, if_exists='append', index=False)
    print(f"Loaded {len(df_accidents)} accident records.")

if __name__ == "__main__":
    init_db()
    load_data()
    print("ETL pipeline completed successfully.")

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_synthetic_data(num_days=30):
    print(f"Generating synthetic data for the last {num_days} days...")
    
    # Base configuration for a fictional city (e.g., center at lat 40.7128, lon -74.0060)
    city_center_lat = 40.7128
    city_center_lon = -74.0060
    
    # Generate Weather Data
    weather_types = ['Clear', 'Rain', 'Fog', 'Snow']
    weather_probs = [0.6, 0.25, 0.1, 0.05]
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=num_days)
    
    date_range = pd.date_range(start=start_date, end=end_date, freq='h')
    
    weather_data = []
    for dt in date_range:
        w_type = np.random.choice(weather_types, p=weather_probs)
        temp = np.random.normal(15, 10) if w_type != 'Snow' else np.random.normal(-5, 5)
        precip = np.random.exponential(2) if w_type in ['Rain', 'Snow'] else 0.0
        vis = np.random.uniform(500, 10000) if w_type in ['Clear', 'Rain'] else np.random.uniform(50, 2000)
        weather_data.append([dt, temp, precip, vis, w_type])
        
    df_weather = pd.DataFrame(weather_data, columns=['timestamp', 'temperature_celsius', 'precipitation_mm', 'visibility_meters', 'weather_type'])
    df_weather.to_csv('data/weather_data.csv', index=False)
    print(f"Generated {len(df_weather)} weather records.")
    
    # Generate Traffic Data
    road_segments = ['Main St', 'Broadway', '1st Ave', 'Highway 50', 'Ring Road']
    traffic_data = []
    
    for dt in date_range:
        for road in road_segments:
            # Simulate peak hours (8-10 AM, 5-7 PM)
            hour = dt.hour
            is_peak = 1 if (8 <= hour <= 10) or (17 <= hour <= 19) else 0
            
            base_count = random.randint(50, 200)
            vehicle_count = base_count + (is_peak * random.randint(100, 300))
            
            # Reduce speed during peak hours or bad weather (simplified)
            base_speed = 60
            speed = base_speed - (is_peak * random.randint(10, 30))
            
            congestion = 'Low'
            if vehicle_count > 300: congestion = 'Severe'
            elif vehicle_count > 200: congestion = 'High'
            elif vehicle_count > 100: congestion = 'Moderate'
                
            lat = city_center_lat + np.random.normal(0, 0.05)
            lon = city_center_lon + np.random.normal(0, 0.05)
            
            traffic_data.append([dt, lat, lon, road, vehicle_count, max(10, speed), congestion])
            
    df_traffic = pd.DataFrame(traffic_data, columns=['timestamp', 'location_lat', 'location_lon', 'road_segment_name', 'vehicle_count', 'average_speed_kmh', 'congestion_level'])
    df_traffic.to_csv('data/traffic_data.csv', index=False)
    print(f"Generated {len(df_traffic)} traffic records.")
    
    # Generate Accident Data
    # Accidents are more likely during bad weather or high traffic
    accident_data = []
    num_accidents = num_days * 5 # average 5 per day
    
    severity_levels = ['Minor', 'Moderate', 'Severe', 'Fatal']
    road_types = ['Highway', 'Intersection', 'Residential']
    
    for _ in range(num_accidents):
        # Pick a random timestamp from our generated weather
        idx = random.randint(0, len(df_weather)-1)
        dt = df_weather.iloc[idx]['timestamp']
        w_type = df_weather.iloc[idx]['weather_type']
        
        lat = city_center_lat + np.random.normal(0, 0.05)
        lon = city_center_lon + np.random.normal(0, 0.05)
        
        # Adjust severity based on weather
        if w_type in ['Snow', 'Fog']:
            sev = np.random.choice(severity_levels, p=[0.2, 0.4, 0.3, 0.1])
        else:
            sev = np.random.choice(severity_levels, p=[0.6, 0.3, 0.09, 0.01])
            
        r_type = random.choice(road_types)
        desc = f"Accident reported on {r_type} during {w_type} conditions."
        
        accident_data.append([dt, lat, lon, sev, w_type, r_type, desc])
        
    df_accidents = pd.DataFrame(accident_data, columns=['timestamp', 'location_lat', 'location_lon', 'severity', 'weather_type', 'road_type', 'description'])
    df_accidents.to_csv('data/accident_data.csv', index=False)
    print(f"Generated {len(df_accidents)} accident records.")

if __name__ == "__main__":
    import os
    if not os.path.exists('data'):
        os.makedirs('data')
    generate_synthetic_data()

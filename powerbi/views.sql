-- SQL Views optimized for Power BI import or DirectQuery

-- View 1: Traffic Flow Summary for Dashboard
CREATE VIEW IF NOT EXISTS v_powerbi_traffic_summary AS
SELECT 
    date(timestamp) as record_date,
    strftime('%H', timestamp) as record_hour,
    road_segment_name,
    AVG(vehicle_count) as avg_vehicle_count,
    AVG(average_speed_kmh) as avg_speed,
    COUNT(CASE WHEN congestion_level IN ('High', 'Severe') THEN 1 END) as high_congestion_instances
FROM traffic_flow
GROUP BY 1, 2, 3;

-- View 2: Accident Hotspot Details
CREATE VIEW IF NOT EXISTS v_powerbi_accident_details AS
SELECT 
    a.id,
    a.timestamp,
    date(a.timestamp) as record_date,
    strftime('%H', a.timestamp) as record_hour,
    a.location_lat,
    a.location_lon,
    a.severity,
    a.road_type,
    a.weather_type,
    w.temperature_celsius,
    w.precipitation_mm
FROM accident_records a
LEFT JOIN weather_conditions w 
  ON date(a.timestamp) = date(w.timestamp) 
  AND strftime('%H', a.timestamp) = strftime('%H', w.timestamp);

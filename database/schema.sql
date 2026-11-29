-- SQL Schema for Smart City Traffic & Accident Analytics

-- Table: traffic_flow
-- Stores continuous data about traffic volume and congestion on different road segments
CREATE TABLE IF NOT EXISTS traffic_flow (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    location_lat REAL NOT NULL,
    location_lon REAL NOT NULL,
    road_segment_name VARCHAR(255),
    vehicle_count INTEGER,
    average_speed_kmh REAL,
    congestion_level VARCHAR(50) -- 'Low', 'Moderate', 'High', 'Severe'
);

-- Table: weather_conditions
-- Stores weather conditions at specific times (can be joined with traffic/accidents)
CREATE TABLE IF NOT EXISTS weather_conditions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    temperature_celsius REAL,
    precipitation_mm REAL,
    visibility_meters REAL,
    weather_type VARCHAR(100) -- 'Clear', 'Rain', 'Fog', 'Snow'
);

-- Table: accident_records
-- Stores details of traffic accidents
CREATE TABLE IF NOT EXISTS accident_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME NOT NULL,
    location_lat REAL NOT NULL,
    location_lon REAL NOT NULL,
    severity VARCHAR(50), -- 'Minor', 'Moderate', 'Severe', 'Fatal'
    weather_type VARCHAR(100),
    road_type VARCHAR(100), -- 'Highway', 'Intersection', 'Residential'
    description TEXT
);

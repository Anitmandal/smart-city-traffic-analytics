# Power BI Dashboard Guidelines

This folder contains resources to help you build the Power BI dashboards for the Smart City Analytics Platform.

## 1. Setup Database Views
Before connecting Power BI, execute the `views.sql` script in your database (SQLite or PostgreSQL) to create optimized views for reporting.

If you are using SQLite, you can use a tool like DB Browser for SQLite to open `smart_city.db` and execute the SQL script. 

## 2. Connect Power BI to Database
1. Open Power BI Desktop.
2. Click **Get Data**.
3. If using **PostgreSQL** (Production/Azure): 
   - Search for "PostgreSQL database"
   - Enter your server details and database name.
   - Choose **DirectQuery** or **Import**.
4. If using **SQLite** (Local Dev):
   - You need the ODBC driver for SQLite installed.
   - Choose **Get Data -> ODBC** and configure the connection to `smart_city.db`.
5. Import the views: `v_powerbi_traffic_summary` and `v_powerbi_accident_details`.

## 3. Building the Dashboards

### Dashboard 1: Traffic Flow & Congestion
- **Line Chart (Time Series):** X-axis: `record_date` / `record_hour`, Y-axis: `avg_vehicle_count`. Legend: `road_segment_name`.
- **Card:** Total incidents of High/Severe congestion (Sum of `high_congestion_instances`).
- **Gauge:** Average Speed across the city.

### Dashboard 2: Accident Hotspots & Road Safety
- **Map Visual (Geospatial Analytics):** Location: Latitude/Longitude. Bubble Size: Count of accidents. Color formatting based on `severity`.
- **Donut Chart:** Count of accidents by `weather_type`.
- **Bar Chart:** Count of accidents by `road_type`.
- **Slicers:** Date range, Hour of day, Severity.

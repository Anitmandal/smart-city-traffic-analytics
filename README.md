# Smart City Traffic & Accident Analytics Platform

An end-to-end data analytics and predictive modeling platform designed to monitor, forecast, and visualize urban mobility and road safety. The project features synthetic data generation, automated ETL, machine learning modeling for accident risk prediction, Holt-Winters time-series forecasting for traffic volume, and a web dashboard built with Streamlit.

---

## 🏗️ Project Architecture & Workflow

The codebase is organized as follows:

1. **Data Generation**: [etl/data_generator.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/etl/data_generator.py) generates synthetic traffic, weather, and accident CSV datasets.
2. **ETL Pipeline**: [etl/pipeline.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/etl/pipeline.py) sets up the SQLite (local) or PostgreSQL (prod) schema using [database/schema.sql](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/database/schema.sql) and loads the CSV data.
3. **ML Training**: [models/train_models.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/models/train_models.py) trains:
   - A Random Forest classifier ([models/accident_predictor.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/models/accident_predictor.py)) to estimate accident severity probabilities.
   - A Holt-Winters exponential smoothing model ([models/traffic_forecaster.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/models/traffic_forecaster.py)) to forecast road congestion volumes.
4. **Interactive Dashboard**: A Streamlit application ([app/main.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/app/main.py)) that houses:
   - **Traffic Flow & Forecasting** ([app/pages/1_Traffic_Flow.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/app/pages/1_Traffic_Flow.py))
   - **Accident Hotspots Geospatial Map** ([app/pages/2_Accident_Hotspots.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/app/pages/2_Accident_Hotspots.py))
   - **Predictive Analytics Tool** ([app/pages/3_Predictive_Analytics.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/app/pages/3_Predictive_Analytics.py))

---

## 🚀 How to Run Locally

### Prerequisites
Make sure you have Python 3.9+ installed.

### 1. Install Dependencies
Clone the repository and install the packages listed in [requirements.txt](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/requirements.txt):
```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables (Optional)
By default, the platform uses a local SQLite database file named `smart_city.db`. If you want to use a PostgreSQL database instead, create a `.env` file in the root directory and specify the URL:
```env
DATABASE_URL=postgresql://user:password@localhost:5432/dbname
```
*(See [database/db_config.py](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/database/db_config.py) for the database loader logic.)*

### 3. Run the ETL Pipeline & Generate Data
Generate sample data and populate your local database:
```bash
# 1. Generate CSVs
python etl/data_generator.py

# 2. Build tables and load data into database
python etl/pipeline.py
```

### 4. Train the Machine Learning Models
Train and serialize the Random Forest and Holt-Winters forecasting models:
```bash
python models/train_models.py
```

### 5. Launch the Dashboard
Run the Streamlit application interface:
```bash
streamlit run app/main.py
```
Open the local URL displayed in the terminal (usually `http://localhost:8501`).

---

## 📊 Business Intelligence & Power BI
To build analytics reports outside of the Streamlit dashboard:
1. Run `views.sql` in your database to generate custom dashboard views.
2. Follow the setup details in the [powerbi/README.md](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/powerbi/README.md) to link Power BI with your database views.

---

## ☁️ Cloud Deployment (Azure)
A complete deployment container setup and Azure instructions (PostgreSQL Flexible Server + Web App for Containers) can be found in the [azure_deployment/deployment_guide.md](file:///c:/Users/ASUS/OneDrive/Desktop/Smart%20City%20Traffic%20&%20Accident%20Analytics/azure_deployment/deployment_guide.md).

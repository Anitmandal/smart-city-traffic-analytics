import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from folium.plugins import HeatMap
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from database.db_config import engine

st.set_page_config(page_title="Accident Hotspots", page_icon="⚠️", layout="wide")

st.title("⚠️ Accident Hotspots & Geospatial Analysis")
st.markdown("Identify high-risk areas based on historical accident data.")

@st.cache_data
def load_accident_data():
    query = "SELECT * FROM accident_records"
    df = pd.read_sql(query, engine)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df

try:
    df_accidents = load_accident_data()
    
    if df_accidents.empty:
        st.warning("No accident data found.")
    else:
        st.sidebar.header("Filters")
        selected_severity = st.sidebar.multiselect(
            "Select Severity", 
            options=df_accidents['severity'].unique(),
            default=df_accidents['severity'].unique()
        )
        
        filtered_df = df_accidents[df_accidents['severity'].isin(selected_severity)]
        
        st.metric("Total Accidents", len(filtered_df))
        
        if not filtered_df.empty:
            # Create a folium map centered on the average coordinates
            avg_lat = filtered_df['location_lat'].mean()
            avg_lon = filtered_df['location_lon'].mean()
            
            m = folium.Map(location=[avg_lat, avg_lon], zoom_start=13)
            
            # Prepare data for HeatMap
            heat_data = [[row['location_lat'], row['location_lon']] for index, row in filtered_df.iterrows()]
            
            # Add HeatMap
            HeatMap(heat_data, radius=15).add_to(m)
            
            # Add markers for Severe/Fatal
            severe_df = filtered_df[filtered_df['severity'].isin(['Severe', 'Fatal'])]
            for index, row in severe_df.iterrows():
                folium.Marker(
                    [row['location_lat'], row['location_lon']],
                    popup=f"Severity: {row['severity']}<br>Weather: {row['weather_type']}",
                    icon=folium.Icon(color='red', icon='info-sign')
                ).add_to(m)
            
            # Display map
            st_folium(m, width=1000, height=500)
            
        else:
            st.info("No data matches the selected filters.")

except Exception as e:
    st.error(f"Error loading map data: {e}")

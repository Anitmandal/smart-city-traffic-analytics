import streamlit as st
import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from models.accident_predictor import AccidentPredictor

st.set_page_config(page_title="Predictive Analytics", page_icon="🔮", layout="wide")

st.title("🔮 Predictive Analytics")
st.markdown("Predict the probability of a severe or fatal accident based on current conditions.")

st.sidebar.header("Input Conditions")

# Input form
weather_type = st.sidebar.selectbox("Weather Condition", ['Clear', 'Rain', 'Fog', 'Snow'])
road_type = st.sidebar.selectbox("Road Type", ['Highway', 'Intersection', 'Residential'])
time = st.sidebar.time_input("Time of Day", datetime.time(8, 0))
day_of_week = st.sidebar.selectbox("Day of Week", [0, 1, 2, 3, 4, 5, 6], format_func=lambda x: ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][x])

# Simulated City Center inputs
st.sidebar.markdown("---")
st.sidebar.markdown("**Location (Coordinates)**")
lat = st.sidebar.number_input("Latitude", value=40.7128)
lon = st.sidebar.number_input("Longitude", value=-74.0060)

if st.sidebar.button("Predict Severity Probability"):
    try:
        predictor = AccidentPredictor()
        predictor.load_model('models/accident_model.pkl')
        
        hour = time.hour
        
        probability = predictor.predict_severity_prob(weather_type, road_type, hour, day_of_week, lat, lon)
        
        st.subheader("Prediction Result")
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Severe/Fatal Accident Probability", f"{probability:.1%}")
        
        with col2:
            if probability > 0.5:
                st.error("⚠️ High Risk Conditions. Extreme caution advised.")
            elif probability > 0.2:
                st.warning("⚡ Moderate Risk Conditions. Drive carefully.")
            else:
                st.success("✅ Low Risk Conditions.")
                
        st.markdown("---")
        st.markdown("### Feature Inputs Summary")
        st.write(f"- **Weather:** {weather_type}")
        st.write(f"- **Road:** {road_type}")
        st.write(f"- **Time:** {time.strftime('%H:%M')} (Hour: {hour})")
        st.write(f"- **Day:** {['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'][day_of_week]}")
        
    except Exception as e:
        st.error(f"Error making prediction: {e}. Ensure models are trained.")

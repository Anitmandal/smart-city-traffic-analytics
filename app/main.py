
import streamlit as st
import sys
from pathlib import Path

# Get the main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Add project directory to Python path
sys.path.insert(0, str(BASE_DIR))

# Import database setup and theme
from startup import setup_database
from app.theme import apply_theme

# Streamlit page configuration
st.set_page_config(
    page_title="Smart City Analytics Platform",
    page_icon="🏙️",
    layout="wide"
)

# Apply dark navy and cyan theme
apply_theme()

# Initialize database
setup_database()

# Main dashboard title
st.title("🏙️ Smart City Traffic & Accident Analytics")

st.markdown("---")

st.markdown("""
### Welcome to the Smart City Analytics Platform!

This platform provides data-driven insights into urban mobility and road safety.
Use the sidebar to navigate between different analytical modules:

1. **🚦 Traffic Flow & Forecasting**
   - Monitor current congestion levels across major road segments.
   - View time-series forecasts for traffic volume.

2. **⚠️ Accident Hotspots**
   - Explore geospatial heatmaps of accident severity.
   - Identify high-risk areas within the city.

3. **🔮 Predictive Analytics**
   - Use our Machine Learning model to predict accident severity probability based on current weather, time, and location.

---
**Data Architecture Overview:**
- **Data Source**: Synthetically generated data simulating Kaggle/OpenStreetMap.
- **Database**: PostgreSQL (SQLite for local development).
- **Machine Learning**: Random Forest (Classification), Holt-Winters (Time-Series).
""")

st.info("👈 Select a page from the sidebar to begin.")

import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore
import json
import os
from datetime import datetime

# Environment variables for Firebase
firebase_config = json.loads(os.getenv('__firebase_config', '{}'))
app_id = os.getenv('__app_id', 'default-app-id')

# Initialize Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate(firebase_config) if firebase_config else None
    if cred:
        firebase_admin.initialize_app(cred)
    else:
        firebase_admin.initialize_app()

db = firestore.client()
collection_path = f'/artifacts/{app_id}/public/data/bus_fleet_status'

def get_buses():
    buses_ref = db.collection(collection_path)
    docs = buses_ref.stream()
    return {doc.id: doc.to_dict() for doc in docs}

# Custom CSS for elegance
st.markdown("""
<style>
    .main { background-color: #f0f8ff; }
    .card { background-color: white; border-radius: 10px; padding: 20px; box-shadow: 0 4px 8px rgba(0,0,0,0.1); margin-bottom: 20px; }
    .title { color: #28a745; font-size: 2.5em; text-align: center; margin-bottom: 20px; }
    .subtitle { color: #007bff; font-size: 1.5em; margin-bottom: 10px; }
    .stDataFrame { border-radius: 8px; }
</style>
""", unsafe_allow_html=True)

st.markdown('<h1 class="title">🚌 Bus Fleet Viewer</h1>', unsafe_allow_html=True)

# Fetch buses
buses = get_buses()
bus_ids = list(buses.keys())

if not buses:
    st.error("No bus data available. Please check Firestore setup.")
else:
    # Layout with columns
    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h2 class="subtitle">Bus Details</h2>', unsafe_allow_html=True)
        
        # Display bus list in a table
        bus_data = []
        for bus_id, data in buses.items():
            last_updated = data.get('lastUpdated')
            last_updated_str = last_updated.strftime("%Y-%m-%d %H:%M:%S") if isinstance(last_updated, datetime) else "N/A"
            bus_data.append({
                "Bus ID": bus_id,
                "Available": "Yes" if data.get('isAvailable', False) else "No",
                "Latitude": data.get('currentLat', 'N/A'),
                "Longitude": data.get('currentLng', 'N/A'),
                "Last Updated": last_updated_str
            })
        
        st.dataframe(bus_data, use_container_width=True)
        
        # Bus selection for map
        selected_bus_id = st.selectbox("Select Bus to View Location", bus_ids, key="bus_select")
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown('<h2 class="subtitle">Bus Location Map</h2>', unsafe_allow_html=True)
        
        if selected_bus_id in buses:
            bus_data = buses[selected_bus_id]
            map_lat = bus_data.get('currentLat', 37.7749)
            map_lng = bus_data.get('currentLng', -122.4194)
            last_updated = bus_data.get('lastUpdated')
            last_updated_str = last_updated.strftime("%Y-%m-%d %H:%M:%S") if isinstance(last_updated, datetime) else "N/A"
            
            map_url = f"https://maps.google.com/maps?q={map_lat},{map_lng}&z=15&output=embed"
            st.components.v1.iframe(map_url, width=600, height=400)
            
            st.markdown(f"**Bus ID:** {selected_bus_id}")
            st.markdown(f"**Latitude:** {map_lat}")
            st.markdown(f"**Longitude:** {map_lng}")
            st.markdown(f"**Last Updated:** {last_updated_str}")
        else:
            st.write("Select a bus to view its location.")
        st.markdown('</div>', unsafe_allow_html=True)
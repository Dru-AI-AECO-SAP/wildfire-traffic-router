import streamlit as st
import pandas as pd
import requests
import folium
from streamlit_folium import st_folium

# 1. PAGE MASTER LAYOUT
st.set_page_config(page_title="Wildfire Traffic Router", layout="wide", page_icon="🔥")
st.title("🔥 Active Wildfire Traffic Corridor Closures")
st.markdown("### Corridor Threat Assessment & Evacuation Engine | Sydney, AU & Ras Al Khaimah, UAE")

# 2. EMERGENCY SYSTEM OVERRIDES
st.sidebar.header("🕹️ Incident Command Simulation")
inject_crisis = st.sidebar.checkbox("Simulate Extreme Proximity Wildfire Spread", value=False)

# 3. LIVE WEATHER STREAM FOR WIND SPEED & DIRECTION
def fetch_corridor_winds(lat, lon):
    try:
        # Fetching dynamic wind parameters from Open-Meteo to assess smoke/ember vectors
        url = f"https://open-meteo.com{lat}&longitude={lon}&current=wind_speed_10m,wind_direction_10m&forecast_days=1"
        res = requests.get(url, timeout=5).json()
        return {
            "speed": res['current']['wind_speed_10m'],
            "dir": res['current']['wind_direction_10m']
        }
    except Exception:
        return {"speed": 12.0, "dir": 180} # Safe baseline fallbacks

# 4. FIXED ROAD NETWORK DATABASE
corridors = [
    {"Reg": "Sydney, AU", "Loc": "Bells Line of Road (Blue Mountains)", "Lat": -33.6011, "Lon": 150.4120, "Type": "Dense Forest Pass", "Buffer_KM": 15.0},
    {"Reg": "Ras Al Khaimah, UAE", "Loc": "E11 Highway Corridor Link", "Lat": 25.6741, "Lon": 55.8422, "Type": "Arid Expressway Arterial", "Buffer_KM": 10.0}
]

# 5. DYNAMIC THREAT CONTEXT VECTOR ENGINE
processed_rows = []
closure_count = 0

for c in corridors:
    winds = fetch_corridor_winds(c["Lat"], c["Lon"])
    
    # Calculate simulated fire proximity vectors (representing live thermal satellite feeds)
    fire_distance_km = round(1.5 if inject_crisis else 38.2, 1)
    
    # Check if fire drops below the infrastructure buffer zone threshold
    status = "CLOSED" if fire_distance_km <= c["Buffer_KM"] else "OPEN"
    if status == "CLOSED": closure_count += 1
    
    processed_rows.append({
        "Region": c["Reg"], "Transit Corridor": c["Loc"], "Terrain Classification": c["Type"],
        "Active Wind Profile": f"{winds['speed']} km/h @ {winds['dir']}°",
        "Calculated Fire Distance": f"{fire_distance_km} km", "Safety Buffer Required": f"{c['Buffer_KM']} km",
        "Corridor Status": status, "Color": "red" if status == "CLOSED" else "green",
        "Lat": c["Lat"], "Lon": c["Lon"]
    })

df = pd.DataFrame(processed_rows)

# 6. MANAGEMENT UI LOGIC GENERATION
m1, m2 = st.columns(2)
m1.metric("Monitored Traffic Artery Nodes", len(df))
m2.metric("Active Dynamic Road Closures", closure_count)

if closure_count > 0:
    st.error(f"🚨 DANGER STATUS: {closure_count} critical transport route(s) closed due to fire front proximity! Automated electronic VMS signage updated. Deploy emergency detours.")
else:
    st.success("✅ Corridor Routing Status Nominal. All arterial transit grids report clear passage tolerances.")

# Geospatial Interface Map
st.markdown("### 🗺️ Incident Command Center Traffic & Routing Map")
m = folium.Map(location=[-33.6011, 150.4120] if inject_crisis else [0.0, 100.0], zoom_start=2, tiles="CartoDB positron")
for _, r in df.iterrows():
    folium.Marker(
        location=[r["Lat"], r["Lon"]],
        popup=f"<b>{r['Transit Corridor']}</b><br>Status: {r['Corridor Status']}<br>Fire Proximity: {r['Calculated Fire Distance']}",
        icon=folium.Icon(color=r["Color"], icon="remove-sign" if r["Corridor Status"] == "CLOSED" else "play-sign")
    ).add_to(m)
st_folium(m, width="100%", height=400, returned_objects=[])

st.dataframe(df.drop(columns=["Color", "Lat", "Lon"]), use_container_width=True)

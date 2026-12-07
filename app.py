import streamlit as st
from get_position import history_to_dataframe
from weather import get_weather, format_weather
from location import get_location
from ocean import ocean_name
from satellites import get_orbit, satellite_position, get_all_orbits,current_positions
from datetime import datetime, timezone
import pandas as pd



st.title("ISS Tracker")

import requests

if st.button("Diagnose CelesTrak"):
    try:
        r = requests.get(
            "https://celestrak.org/NORAD/elements/gp.php",
            params={"CATNR": 25544, "FORMAT": "TLE"},
            timeout=15,
        )
        st.write(f"Status code: {r.status_code}")
        st.code(r.text[:300])
    except requests.RequestException as e:
        st.write(f"Request failed: {e}")

if "history" not in st.session_state:
    st.session_state.history = []    

@st.fragment(run_every=10)


def show_tracker():
    if "orbit" not in st.session_state or st.session_state["orbit"] is None:
        st.session_state["orbit"] = get_orbit(25544)

    if st.session_state["orbit"] is None:
        st.error("Orbit data couldn't be loaded")
        return


    name, line1, line2 = st.session_state["orbit"]
    lat,lon = satellite_position(name,line1,line2)
    when = datetime.now(timezone.utc)
    st.session_state.history.append((lat,lon,name))

    st.metric("Latitude",f"{lat:.2f}")
    st.metric("Longitude",f"{lon:.2f}")
    st.write(f"Last updated: {when.strftime('%H:%M:%S')} UTC")
    df = history_to_dataframe(st.session_state.history)
    st.write(f"Positions collected: {len(st.session_state.history)}")

    loca = get_location(lat, lon)
    if loca is None:
        st.write(f"Currently over the {ocean_name(lat,lon)}")
    else:
        st.write(f"Currently over: {loca}")

    weath = get_weather(lat,lon)
    if weath is None:
        st.warning("Weather unavailable")
    else:
        temp,cloud,wind = weath
        st.write(format_weather(temp,cloud,wind))

        
    st.map(df, zoom= 6)


show_tracker()

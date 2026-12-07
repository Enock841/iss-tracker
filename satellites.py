from skyfield.api import EarthSatellite, load, wgs84
from datetime import datetime, timezone, timedelta
import requests
URL = "https://celestrak.org/NORAD/elements/gp.php"
SATELLITES = {"ISS":25544,"Hubble":20580}


def fetch_tle(catnr):
    try:
        response = requests.get(URL,params={"CATNR":catnr,"FORMAT":"TLE"}, timeout=10)
        response.raise_for_status()
        data = response.text
        return data
    
    except requests.RequestException as e:
        print(f"Could not fetch orbit: {e}")
        return None


def parse_tle(text):
    lines = text.splitlines()
    if len(lines) != 3:
        print(f"Unexpected orbit reply: {text[:200]}")
        return None
    else:
        name, line1, line2 = lines
        return name.strip(),line1,line2


def satellite_position(name,line1,line2):
    ts = load.timescale()
    my_sat = EarthSatellite(line1,line2,name,ts)
    t = ts.now()
    geocentric = my_sat.at(t)
    lat, lon = wgs84.latlon_of(geocentric)
    return float(lat.degrees), float(lon.degrees)


def get_orbit(catnr):
    res = fetch_tle(catnr)
    if res is None:
        return None
    else:
        return parse_tle(res)
    
def position_in(name,line1,line2,minutes):
    ts = load.timescale()
    my_sat = EarthSatellite(line1,line2,name,ts)
    t = ts.now() + timedelta(minutes = minutes)
    geocentric = my_sat.at(t)
    lat, lon = wgs84.latlon_of(geocentric)
    return float(lat.degrees), float(lon.degrees)

def orbit_path(name,line1, line2,minutes):
    path = []
    for i in range(minutes + 1):
        data = position_in(name,line1,line2,i)
        path.append(data)
    return path

def get_all_orbits():
    orbits = {}
    for label,catnr in SATELLITES.items():
        data = get_orbit(catnr)
        if data is not None:
            orbits[label] = data
    return orbits

def current_positions(orbits):
    positions = {}
    for label,orbit in orbits.items():
        name,line1,line2 = orbit
        positions[label] = satellite_position(name,line1,line2)

    return positions


if __name__ == "__main__":
    orbits = get_all_orbits()
    positions = current_positions(orbits)
    for label, position in positions.items():
        print(label, position)
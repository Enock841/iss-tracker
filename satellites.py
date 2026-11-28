from skyfield.api import EarthSatellite, load, wgs84
import requests
URL = "https://celestrak.org/NORAD/elements/gp.php"


def fetch_tle(catnr):
    try:
        response = requests.get(URL,params={"CATNR":catnr,"FORMAT":"TLE"}, timeout=5)
        response.raise_for_status()
        data = response.text
        return data
    
    except requests.RequestException as e:
        print(f"Could not fetch orbit: {e}")
        return None


def parse_tle(text):
    lines = text.splitlines()
    if len(lines) != 3:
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


if __name__ == "__main__":
    print(get_orbit(25544))
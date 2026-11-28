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

    
if __name__ == "__main__":
    text = fetch_tle(25544)
    if text is None:
        print("No orbit data")
    else:
        print(parse_tle(text))
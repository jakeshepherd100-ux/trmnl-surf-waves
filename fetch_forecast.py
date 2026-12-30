"""Save the weather, sea and water-level replies to forecast.json, as a backup for when a source is down.
The requests match those in the TRMNL surf script, reaching two days further ahead."""
import json
import sys
import time
import urllib.request

LA = "&timezone=America%2FLos_Angeles"
MARINE = ("https://marine-api.open-meteo.com/v1/marine?latitude=32.78&longitude=-117.30"
          "&hourly=swell_wave_direction&current=sea_surface_temperature"
          "&temperature_unit=fahrenheit&forecast_days=5" + LA)
WEATHER = ("https://api.open-meteo.com/v1/forecast?latitude=32.77&longitude=-117.25"
           "&hourly=wind_speed_10m,wind_direction_10m"
           "&daily=sunrise,sunset,temperature_2m_max,precipitation_probability_max,precipitation_sum"
           "&wind_speed_unit=mph&temperature_unit=fahrenheit&precipitation_unit=inch"
           "&past_days=3&forecast_days=5" + LA)
OBSERVED = ("https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?station=9410230&product=water_level"
            "&datum=MLLW&units=english&time_zone=lst_ldt&format=json&range=24")      # the sensor can lag hours


def reply(url):
    request = urllib.request.Request(url, headers={"User-Agent": "trmnl-surf-screen/1.0"})
    with urllib.request.urlopen(request, timeout=30) as r:
        return json.load(r)


data, failed = {}, []
for name, url in (("weather", WEATHER), ("marine", MARINE), ("observed", OBSERVED)):
    try:
        data[name] = reply(url)
    except Exception as e:
        failed.append("{}: {}".format(name, e))
if data:                        # keep what did answer
    try:
        with open("forecast.json") as f:
            data = dict(json.load(f), **data)
    except (OSError, ValueError):
        pass
    data["fetched"] = int(time.time())
    with open("forecast.json", "w") as f:
        json.dump(data, f, separators=(",", ":"))
print("saved", sorted(data))
if failed:
    sys.exit("; ".join(failed))

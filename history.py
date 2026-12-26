"""Append the last day's hourly conditions at each spot to history/YYYY-MM.csv.

Run after fetch_waves.py. Waves are CDIP's model, swell and wind Open-Meteo's, tide NOAA's prediction.
"""
import csv
import json
import os
import time
import urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

SPOTS = {"D0346": "OB Pier", "D0320": "Sunset Cliffs", "D0424": "PB Point", "D0506": "Scripps"}
FIELDS = ["time", "spot", "wave_ft", "period_s", "swell_from_deg", "wind_mph", "wind_from_deg", "tide_ft", "tide_rising"]
LA = ZoneInfo("America/Los_Angeles")


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "trmnl-surf-screen/1.0"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        return json.load(reply)


def hourly(url, *keys):
    data = get(url + "&past_days=2&forecast_days=1&timeformat=unixtime")["hourly"]
    return {t: values for t, *values in zip(data["time"], *(data[k] for k in keys))}


now = int(time.time())
with open("waves.json") as f:
    waves = json.load(f)["spots"]
swell = hourly("https://marine-api.open-meteo.com/v1/marine?latitude=32.78&longitude=-117.30"
               "&hourly=swell_wave_direction", "swell_wave_direction")
wind = hourly("https://api.open-meteo.com/v1/forecast?latitude=32.77&longitude=-117.25"
              "&hourly=wind_speed_10m,wind_direction_10m&wind_speed_unit=mph",
              "wind_speed_10m", "wind_direction_10m")
tides = get("https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?station=9410230&product=predictions"
            "&datum=MLLW&units=english&time_zone=gmt&format=json&interval=h&range=72&begin_date="
            + time.strftime("%Y%m%d", time.gmtime(now - 2 * 86400)))["predictions"]
tide = {int(datetime.strptime(p["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()): float(p["v"])
        for p in tides}

months = {}
for hour in range((now // 3600 - 23) * 3600, now + 1, 3600):
    if hour not in swell or hour not in wind or hour not in tide or hour + 3600 not in tide:
        continue
    local = datetime.fromtimestamp(hour, LA)
    for point, name in SPOTS.items():
        t, feet, period = min(waves[point], key=lambda r: abs(r[0] - hour))
        if abs(t - hour) > 2 * 3600:
            continue
        months.setdefault(local.strftime("%Y-%m"), []).append(dict(zip(FIELDS, [
            local.isoformat(timespec="minutes"), name, feet, period, swell[hour][0],
            wind[hour][0], wind[hour][1], tide[hour], int(tide[hour + 3600] > tide[hour])])))

os.makedirs("history", exist_ok=True)
for month, new in months.items():
    path = "history/{}.csv".format(month)
    rows = {}
    if os.path.exists(path):
        with open(path, newline="") as f:
            rows = {(r["time"], r["spot"]): r for r in csv.DictReader(f)}
    rows.update({(r["time"], r["spot"]): r for r in new})     # newest model run wins
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, FIELDS)
        writer.writeheader()
        writer.writerows(rows[k] for k in sorted(rows))
    print(path, len(rows), "rows")

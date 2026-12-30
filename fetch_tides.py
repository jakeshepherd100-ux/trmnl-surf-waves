"""Save ten days of NOAA La Jolla tide predictions to tides.json, as a backup for when NOAA is slow.
Predictions are fixed in advance, so a saved copy reads the same as a fresh one."""
import json
import sys
import time
import urllib.request
from datetime import datetime, timedelta, timezone

URL = ("https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?station=9410230"
       "&product=predictions&datum=MLLW&units=english&time_zone=lst_ldt&format=json"
       "&begin_date={:%Y%m%d}&range=264&interval={}")


def rows(interval):
    start = datetime.now(timezone.utc) - timedelta(days=2)     # covers "yesterday" in Pacific time
    request = urllib.request.Request(URL.format(start, interval), headers={"User-Agent": "trmnl-surf-screen/1.0"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        return json.load(reply)["predictions"]


data = {interval: rows(interval) for interval in ("h", "30", "hilo")}
if not all(data.values()):
    sys.exit("an interval returned no rows")
with open("tides.json", "w") as f:
    json.dump(dict(data, fetched=int(time.time())), f, separators=(",", ":"))
print({k: len(v) for k, v in data.items()})

"""Save CDIP nearshore wave forecasts for four San Diego points to waves.json."""
import json
import re
import sys
import time
import urllib.request

POINTS = ["D0346", "D0320", "D0424", "D0506"]
URL = ("https://thredds.cdip.ucsd.edu/thredds/dodsC/cdip/model/MOP_alongshore/"
       "{}_forecast.nc.ascii?waveTime,waveHs,waveTp")


def rows(point):
    request = urllib.request.Request(URL.format(point), headers={"User-Agent": "trmnl-surf-screen/1.0"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        found = dict(re.findall(r"^(wave\w+)\[\d+\]\n(.+)$", reply.read().decode(), re.M))
    t, hs, tp = ([float(x) for x in found[k].split(",")] for k in ("waveTime", "waveHs", "waveTp"))
    start, end = time.time() - 86400, time.time() + 5 * 86400
    return [[int(a), round(b * 3.28084, 2), round(c, 1)]
            for a, b, c in zip(t, hs, tp) if start <= a <= end and 0 <= b < 30]


data = {point: rows(point) for point in POINTS}     # any failure stops the job; the old file stays
if not all(data.values()):
    sys.exit("a point returned no rows")
with open("waves.json", "w") as f:
    json.dump({"fetched": int(time.time()), "spots": data}, f, separators=(",", ":"))
print({k: len(v) for k, v in data.items()})

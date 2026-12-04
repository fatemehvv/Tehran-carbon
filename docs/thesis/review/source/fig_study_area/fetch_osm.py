"""Boundaries for figure 3-2 (study area) from OpenStreetMap, through its Nominatim service.

    python3 fetch_osm.py <out osm_bounds.json>

Three counties of the core (Tehran, Rey, Shemiranat) and the 22 municipal districts ("منطقه N شهر تهران"), as WKT in
lon/lat. Downloaded 13 Azar 1405 (2026-12-04). Data (c) OpenStreetMap contributors, ODbL.
"""
import json
import sys
import time
import urllib.parse
import urllib.request

from shapely.geometry import shape

UA = {"User-Agent": "thesis-figure-script/1.0"}
FA = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
URL = "https://nominatim.openstreetmap.org/"


def get(path, **p):
    req = urllib.request.Request(URL + path + "?" + urllib.parse.urlencode(p), headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


counties = {"تهران": 6554970, "ری": 6555053, "شمیرانات": 6555104}     # relations "شهرستان تهران" etc.
districts = {}
for n in range(1, 23):
    name = f"منطقه {str(n).translate(FA)} شهر تهران"
    res = get("search", q=name, format="jsonv2", limit=5)
    hit = [e for e in res if e["osm_type"] == "relation" and e["display_name"].split(",")[0].strip() == name]
    assert len(hit) == 1, (name, res)
    districts[n] = hit[0]["osm_id"]
    time.sleep(1.1)                                   # Nominatim usage policy: at most one request a second
ids = ",".join(f"R{i}" for i in list(counties.values()) + list(districts.values()))
by_id = {f["properties"]["osm_id"]: f["geometry"] for f in
         get("lookup", osm_ids=ids, format="geojson", polygon_geojson=1)["features"]}
out = {"source": "OpenStreetMap (Nominatim), 2026-12-04; (c) OpenStreetMap contributors, ODbL",
       "osm_relations": {"counties": counties, "districts": districts},
       "counties": {k: shape(by_id[v]).wkt for k, v in counties.items()},
       "districts": {str(k): shape(by_id[v]).wkt for k, v in districts.items()}}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False)
print("written", sys.argv[1])

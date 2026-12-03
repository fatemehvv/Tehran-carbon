"""Copy the v2 results into the folder layout and file names of the old RQ1 package (outputs/ for 1403,
outputs_1402/ for 1402, GeoPackage files where the old package wrote GeoPackages), so the RQ2 code can read them
unchanged. Run after run_rq1_all.sh:   python export_for_rq2.py
Result: for_rq2/outputs/... and for_rq2/outputs_1402/...  -> copy these two folders into the RQ2 package folder.
(Checked against the old file names; the RQ2 code itself was not available when this was written.)"""
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd

import geo_lite as gl
import geodata as gd

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "outputs" / "v2"
DST = ROOT / "for_rq2"
G, FR = gd.grid_fractions()
D = gd.districts().set_index("district_id")


def cell_poly(r, c):
    x0, y0, x1, y1 = gd.GRID.cell_bounds(r, c)
    return [[np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]])]]


ea, eg = gl.read_gpkg(ROOT / "inputs" / "L2" / "osm_roads.gpkg", "edges")
line_of = {(a["u"], a["v"]): g[1] for a, g in zip(ea, eg)}

for year, name in [(1403, "outputs"), (1402, "outputs_1402")]:
    s, o = SRC / str(year), DST / name
    for layer in ["L1", "L2", "L3"]:
        (o / layer).mkdir(parents=True, exist_ok=True)
    for f in (s / "L1").glob("*"):
        shutil.copy2(f, o / "L1" / f.name)
    for f in (s / "L3").glob("*"):
        shutil.copy2(f, o / "L3" / f.name)
    for f in ["L2_summary.json", "L2_traffic_speed_check.csv", f"L2_state_{year}.pkl", f"L2_districts22_{year}.csv", "L2_peak_calibration.csv"]:
        if (s / "L2" / f).exists():
            shutil.copy2(s / "L2" / f, o / "L2" / f)
    # grid
    g = pd.read_csv(s / "L2" / f"L2_grid_1km_{year}.csv").drop(columns=["lon", "lat", "cell_area_m2"])
    gl.write_gpkg(o / "L2" / f"L2_grid_1km_{year}.gpkg", f"L2_grid_1km_{year}", g, "MultiPolygon",
                  [cell_poly(r, c) for r, c in zip(g.row, g.col)])
    # districts (old column name population_1403 kept as an alias)
    d = pd.read_csv(s / "L2" / f"L2_districts22_{year}.csv")
    d["population_1403"] = d["population"]
    d.to_csv(o / "L2" / f"L2_districts22_{year}.csv", index=False, encoding="utf-8-sig")
    gl.write_gpkg(o / "L2" / f"L2_districts22_{year}.gpkg", f"L2_districts22_{year}", d, "MultiPolygon",
                  [D.loc[i, "polys"] for i in d.district_id])
    # roads
    rl = pd.read_csv(s / "L2" / f"L2_road_links_{year}.csv")
    gl.write_gpkg(o / "L2" / f"L2_road_links_{year}.gpkg", f"L2_road_links_{year}", rl.drop(columns=["mid_lon", "mid_lat"]),
                  "LineString", [line_of[(u, v)] for u, v in zip(rl.u, rl.v)])
    # power plants
    pp = pd.read_csv(s / "L2" / "L2_power_plants.csv")
    gl.write_gpkg(o / "L2" / "L2_power_plants.gpkg", "L2_power_plants", pp.drop(columns=["rep_lon", "rep_lat"]), "Point",
                  list(zip(pp.rep_lon, pp.rep_lat)))
    # hotspots
    h = pd.read_csv(s / "L3" / "L3_hotspots_DS.csv")
    gl.write_gpkg(o / "L3" / "L3_hotspots_DS.gpkg", "L3_hotspots_DS", h, "MultiPolygon", [D.loc[i, "polys"] for i in h.district_id])

# shared L0 / OD files (old package kept these in outputs/L2, built from 1403)
o = DST / "outputs" / "L2"
gl.write_gpkg(o / "L0_grid.gpkg", "L0_grid", G[["cell_id", "row", "col", "cell_area_m2"]], "MultiPolygon",
              [cell_poly(r, c) for r, c in zip(G.row, G.col)])
FR.to_csv(o / "grid_district_fractions.csv", index=False)
p = SRC / "1403" / "L2prep"
shutil.copy2(p / "OD_gravity_typical_day.csv", o / "OD_gravity_1403_typical_day.csv")
shutil.copy2(p / "OD_summary.csv", o / "OD_summary.csv")
dd = pd.read_csv(p / "districts.csv"); dd["population_1403"] = dd["population"]
dd.to_csv(o / "districts_1403.csv", index=False, encoding="utf-8-sig")
print("written:", sorted(str(x.relative_to(DST)) for x in DST.rglob("*.gpkg")))

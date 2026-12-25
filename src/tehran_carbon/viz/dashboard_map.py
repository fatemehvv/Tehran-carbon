"""District outlines of the dashboard maps (docs/dashboard/map.js).

    python3 src/tehran_carbon/viz/dashboard_map.py

The 22 districts come from OpenStreetMap (docs/thesis/review/source/fig_study_area/osm_bounds.json, as in figure 3-2 of
the thesis). They are only drawn: every number of the page is computed with the district file of the pipeline.
Shared borders are simplified together, so neighbours stay joined. One plane for outlines and grid: x and y in cells of
the 1/120 degree analysis grid from its north-west corner (50.85 E, 35.95 N); a cell is `aspect` as wide as it is high.
hot = first row and column of the cropped hotspot grid of data.js in the analysis grid (found by shifting it
over the cells that have CO2 in both years: only with this shift does every label cell have CO2).
"""
import json
import math
from pathlib import Path

import shapely
from shapely import wkt

ROOT = Path(__file__).resolve().parents[3]
LON0, LAT0, D = 50.85, 35.95, 1 / 120
TOL = 0.0006                                             # degrees, about 60 m


def main():
    src = json.loads((ROOT / "docs/thesis/review/source/fig_study_area/osm_bounds.json").read_text(encoding="utf-8"))
    geo = [shapely.make_valid(wkt.loads(src["districts"][str(i)])) for i in range(1, 23)]
    # slivers that belong to no district (squares, digitising gaps) go to the district with the longest shared border
    for hole in shapely.get_parts(shapely.polygons([r for part in shapely.get_parts(shapely.union_all(geo)) for r in part.interiors])):
        near = max(range(22), key=lambda i: shapely.length(shapely.intersection(geo[i], hole.exterior)))
        geo[near] = shapely.union_all([geo[near], hole])
    geo = shapely.coverage_simplify(geo, TOL)
    aspect = math.cos(math.radians(35.7))
    xy = lambda p: (round((p[0] - LON0) / D * aspect, 2), round((LAT0 - p[1]) / D, 2))
    paths, labels, box = [], [], [1e9, 1e9, -1e9, -1e9]
    for g in geo:
        polys = [p for p in getattr(g, "geoms", [g]) if p.geom_type == "Polygon" and p.area > 1e-6]
        d = ""
        for p in polys:
            for ring in (p.exterior, *(q for q in p.interiors if shapely.Polygon(q).area > 1e-5)):
                pts = [xy(c) for c in ring.coords[:-1]]
                d += "M" + "L".join(f"{x:g} {y:g}" for x, y in pts) + "Z"
                box = [min(box[0], *(x for x, _ in pts)), min(box[1], *(y for _, y in pts)),
                       max(box[2], *(x for x, _ in pts)), max(box[3], *(y for _, y in pts))]
        big = max(polys, key=lambda p: p.area)
        c = shapely.maximum_inscribed_circle(big).coords[0]   # the roomiest point of the district
        paths.append(d)
        labels.append(xy(c))
    out = dict(source=src["source"], aspect=round(aspect, 5), box=[round(v, 2) for v in box], hot=[0, HOT_COL],
               paths=paths, labels=labels)
    path = ROOT / "docs/dashboard/map.js"
    path.write_text("window.TEHRAN_MAP = " + json.dumps(out, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(path.relative_to(ROOT), f"{path.stat().st_size / 1e3:.0f} kB", out["box"])


HOT_COL = 14

if __name__ == "__main__":
    main()

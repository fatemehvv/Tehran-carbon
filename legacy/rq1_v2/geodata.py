"""Shared, cached geodata for L2/L3 (built on geo_lite; no GeoPandas needed).

Provides:
  districts()      -> DataFrame district_id, polys (lon/lat), area_m2, rep_lon/rep_lat (representative point)
  counties()       -> DataFrame cname (normalised), polys, area_m2
  grid_fractions() -> L0 grid table (cell_id,row,col,lon/lat centre, cell_area_m2) and the district overlay table
  county_of_points(lon, lat, statistical) -> county name per point
     statistical=False : the polygon of the 1400 county shapefile (what v1 did)
     statistical=True  : any point inside the 22 municipal districts belongs to "تهران" (Tehran city is one census
                         and one gas-statistics unit), other points keep their polygon county.
"""
import pickle
import re
from functools import lru_cache

import numpy as np
import pandas as pd

import geo_lite as gl
from year_config import IN, L0DIR

RES = 1 / 120
WEST, SOUTH, EAST, NORTH = 50.85, 35.35, 51.90, 35.95
GRID = gl.Grid(WEST, SOUTH, EAST, NORTH, RES)


def norm(s):
    return re.sub(r"[\s‌]", "", str(s)).replace("ي", "ی").replace("ك", "ک")


def _cache(name, fn):
    f = L0DIR / f"{name}.pkl"
    if f.exists():
        return pickle.loads(f.read_bytes())
    v = fn()
    f.write_bytes(pickle.dumps(v))
    return v


@lru_cache(None)
def districts():
    def build():
        a, g = gl.read_geojson(IN / "Tehran_Districts22.geojson")
        rows = []
        for at, ge in zip(a, g):
            P = gl.polygons_of(ge)
            rp = gl.representative_point(P)
            rows.append(dict(district_id=at["district_id"], district=int(at["district"]), polys=P,
                             area_m2=gl.polygon_area_m2(P), rep_lon=rp[0], rep_lat=rp[1]))
        return pd.DataFrame(rows).sort_values("district_id").reset_index(drop=True)
    return _cache("districts", build)


@lru_cache(None)
def counties():
    def build():
        a, g = gl.read_shp(IN / "counties.shp")
        return pd.DataFrame([dict(cname=norm(at["CityName"]), polys=gl.polygons_of(ge), area_m2=gl.polygon_area_m2(gl.polygons_of(ge)))
                             for at, ge in zip(a, g)])
    return _cache("counties", build)


def city_polys():
    return [p for P in districts().polys for p in P]


def district_of_points(lon, lat):
    out = np.full(len(lon), None, dtype=object)
    for _, d in districts().iterrows():
        m = gl.points_in_polys(lon, lat, d.polys) & (out == None)  # noqa: E711
        out[m] = d.district_id
    return out


def county_of_points(lon, lat, statistical):
    lon = np.asarray(lon, float); lat = np.asarray(lat, float)
    out = np.full(len(lon), None, dtype=object)
    if statistical:
        out[gl.points_in_polys(lon, lat, city_polys())] = norm("تهران")
    for _, c in counties().iterrows():
        m = (out == None) & gl.points_in_polys(lon, lat, c.polys)  # noqa: E711
        out[m] = c.cname
    return out


@lru_cache(None)
def grid_fractions():
    """L0 grid cells + exact polygon overlay with the 22 districts (frac_of_cell, frac_of_district)."""
    def build():
        cells = []
        for r in range(GRID.ny):
            for c in range(GRID.nx):
                x0, y0, x1, y1 = GRID.cell_bounds(r, c)
                cells.append(dict(cell_id=r * GRID.nx + c, row=r, col=c, lon=(x0 + x1) / 2, lat=(y0 + y1) / 2))
        G = pd.DataFrame(cells)
        G["cell_area_m2"] = [GRID.cell_area_m2(r, c) for r, c in zip(G.row, G.col)]
        ov = []
        D = districts()
        for _, d in D.iterrows():
            for cid, a in GRID.polygon_cell_areas(d.polys).items():
                ov.append(dict(cell_id=cid, district_id=d.district_id, inter_m2=a))
        ov = pd.DataFrame(ov).merge(G[["cell_id", "cell_area_m2"]], on="cell_id")
        ov["frac_of_cell"] = ov.inter_m2 / ov.cell_area_m2
        ov = ov.merge(D[["district_id", "area_m2"]], on="district_id")
        ov["frac_of_district"] = ov.inter_m2 / ov.area_m2
        return G, ov[["cell_id", "district_id", "frac_of_cell", "frac_of_district"]]
    return _cache("grid_fractions", build)


@lru_cache(None)
def ghsl_pixels():
    """GHSL 2020 100 m pixels with any building volume or population: lon, lat, vres, vnres, pop, county (both rules)."""
    def build():
        A, T, nod = gl.read_geotiff(IN / "L2" / "ghsl_2020_100m.tif")
        vt, vn, pop = A
        rr, cc = np.nonzero((vt > 0) | (pop > 0))
        lon = T["x0"] + (cc + 0.5) * T["dx"]; lat = T["y0"] - (rr + 0.5) * T["dy"]
        px = pd.DataFrame(dict(lon=lon, lat=lat, vres=np.clip(vt[rr, cc] - vn[rr, cc], 0, None), vnres=vn[rr, cc], pop=pop[rr, cc]))
        px["county_poly"] = county_of_points(px.lon.values, px.lat.values, statistical=False)
        px["county_stat"] = county_of_points(px.lon.values, px.lat.values, statistical=True)
        px["district_id"] = district_of_points(px.lon.values, px.lat.values)
        px["cell_id"] = GRID.cell_of(px.lon.values, px.lat.values)
        ind = osm_industrial()
        ind = ind[~ind.power.isin(["plant", "plantq", "substation"])]
        px["in_industrial"] = gl.points_in_polys(px.lon.values, px.lat.values, [p for P in ind.polys for p in P])
        return px
    return _cache("ghsl_pixels", build)


@lru_cache(None)
def osm_industrial():
    def build():
        a, g = gl.read_gpkg(IN / "L2" / "osm_industrial.gpkg")
        df = pd.DataFrame(a)
        df["polys"] = [gl.polygons_of(x) if x else None for x in g]
        df = df[df.polys.notna()].copy()
        df["area_m2"] = [gl.polygon_area_m2(P) for P in df.polys]
        df = df[df.area_m2 > 0].copy()
        rp = np.array([gl.representative_point(P) for P in df.polys])
        df["rep_lon"], df["rep_lat"] = rp[:, 0], rp[:, 1]
        df["county_poly"] = county_of_points(df.rep_lon.values, df.rep_lat.values, statistical=False)
        df["county_stat"] = county_of_points(df.rep_lon.values, df.rep_lat.values, statistical=True)
        cells = []
        for P in df.polys:
            ca = GRID.polygon_cell_areas(P)
            A0 = gl.polygon_area_m2(P)
            cells.append({k: v / A0 for k, v in ca.items()} if A0 > 0 else {})
        df["cell_frac"] = cells           # share of the polygon's TOTAL area in each cell (off-grid part is lost, as in v1)
        return df.reset_index(drop=True)
    return _cache("osm_industrial", build)


@lru_cache(None)
def osm_roads():
    """Edges with geometry-derived length, midpoint and cell length shares; nodes with lon/lat."""
    def build():
        a, g = gl.read_gpkg(IN / "L2" / "osm_roads.gpkg", "edges")
        E = pd.DataFrame(a)
        E["line"] = [x[1] for x in g]
        E["len_m_geom"] = [gl.line_length_m(l) for l in E.line]
        mp = np.array([gl.line_midpoint(l) for l in E.line])
        E["mid_lon"], E["mid_lat"] = mp[:, 0], mp[:, 1]
        cl = []
        for l in E.line:
            d = GRID.line_cell_lengths(l)
            L0 = gl.line_length_m(l)
            cl.append({k: v / L0 for k, v in d.items()} if L0 > 0 else {})
        E["cell_frac"] = cl
        na, ng = gl.read_gpkg(IN / "L2" / "osm_roads.gpkg", "nodes")
        N = pd.DataFrame(na)
        N["lon"] = [p[1][0] for p in ng]; N["lat"] = [p[1][1] for p in ng]
        N["X"], N["Y"] = gl.utm39(N.lon.values, N.lat.values)
        return E.drop(columns=["line"]), N
    return _cache("osm_roads", build)

"""Layer 2 (L2) - spatio-temporal allocation of the L1 sector totals (RQ1 v2; GeoPandas-free via geo_lite).

Run after l1_sector_totals.py and l2_prep.py:   TEHRAN_YEAR=1403 RQ1_VARIANT=v2 python l2_allocate.py
Outputs: outputs/<variant>/<year>/L2/

Same sector logic as v1 (see v1 docstring), with these v2 options (year_config.OPTIONS):
  statistical_counties : county gas statistics follow statistical counties. The whole of Tehran city (22 districts)
        belongs to "تهران" county, as in the census and the gas company's per-capita figures (Tehran county
        ~1,000 m3/person; the shapefile polygons would put district 1 in Shemiranat at ~300 m3/person and parts of
        districts 18-19 in Eslamshahr, outside CORE, where buildings got no gas at all). Point sources (power plants)
        keep their polygon county, because the plant meter sits in that county.
  calibrate_peak       : the peak-hour demand factor is chosen so that the modelled district peak speeds match the
        reported district peak speeds (TR03 "متوسط سرعت" in peak hours) on average (geometric mean ratio = 1).
  alpha_energy_basis   : closure ratio = OD fuel energy / (gasoline + CNG) energy sold in CORE (v1: litres of
        gasoline only).
"""
import json
import pickle
import re

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

import geo_lite as gl
import geodata as gd
from year_config import YEAR, C, OPT, IN, out

L1, PREP, OUT = out("L1"), out("L2prep"), out("L2")
rng = np.random.default_rng(1403)
norm = gd.norm
CNTY = "county_stat" if OPT["statistical_counties"] else "county_poly"
log = {}

lines = pd.read_csv(L1 / f"L1_sector_lines_{YEAR}.csv")
prof = pd.read_csv(L1 / f"L1_monthly_profiles_{YEAR}.csv")
G, FR = gd.grid_fractions()
D = gd.districts()
CORE = [norm(x) for x in ["تهران", "ری", "شمیرانات"]]


def L1val(sector, sub=None, boundary=None):
    m = lines.sector == sector
    if sub is not None:
        m &= lines.subsector == sub
    if boundary is not None:
        m &= lines.boundary.map(norm).str.endswith(norm(boundary))
    return float(lines.loc[m, "tCO2_central"].sum())


def frac_dicts_to_cells(fracs, weights):
    s = {}
    for d, w in zip(fracs, weights):
        for k, f in d.items():
            s[k] = s.get(k, 0.0) + w * f
    return pd.Series(s, dtype=float)


layers = {}
# ============================================================ 1. buildings (GHSL)
px = gd.ghsl_pixels()
px = px[px.county_poly.notna()]                      # v1: pixels inside some county polygon
res_s, com_s, lost = [], [], 0.0
for c in CORE:
    sub = px[px[CNTY] == c]
    for col, subsector, store in [("vres", "residential", res_s), ("vnres", "commercial_public", com_s)]:
        tot = L1val("buildings", subsector, c)
        wcol = sub[col].where(~(sub.in_industrial & (col == "vnres") & OPT["commercial_excl_industrial"]), 0.0)
        w = wcol / wcol.sum() * tot
        ing = sub.cell_id >= 0
        lost += float(w[~ing].sum())
        store.append(w[ing].groupby(sub.cell_id[ing]).sum())
layers["buildings_residential"] = pd.concat(res_s).groupby(level=0).sum()
layers["buildings_commercial"] = pd.concat(com_s).groupby(level=0).sum()
log["buildings_off_grid_Mt"] = lost / 1e6
print("buildings allocated:", round(layers["buildings_residential"].sum() / 1e6, 2), "+",
      round(layers["buildings_commercial"].sum() / 1e6, 2), "Mt; off-grid", round(lost / 1e6, 3))

# ============================================================ 2. industry and 3. power plants (OSM polygons)
ind = gd.osm_industrial()
plants_osm = ind[ind.power.isin(["plant", "plantq"])].copy()
indus = ind[~ind.power.isin(["plant", "plantq", "substation"])].copy()
ind_parts = []
for c in CORE:
    sub = indus[indus[CNTY] == c]
    w = sub.area_m2 / sub.area_m2.sum() * L1val("industry", None, c)
    ind_parts.append(frac_dicts_to_cells(sub.cell_frac, w))
layers["industry"] = pd.concat(ind_parts).groupby(level=0).sum()

HYDRO = ["سد", "Hydro", "لتیان", "کلان", "لوارک"]
plants = plants_osm[plants_osm["name"].notna() & (plants_osm["name"].astype(str) != "nan")].copy()
plants = plants[~plants.apply(lambda r: any(h in str(r["name"]) + str(r.get("name:en", "")) for h in HYDRO), axis=1)]
cap = {"بعثت": 247.5, "طرشت": 50.0, "ری": 128.0, "دماوند": 2800.0, "رودشور": 954.0, "پرند": 954.0}
plants["cap_mw"] = plants["name"].map(lambda n: next((v for k, v in cap.items() if k in str(n)), np.nan))
pp = []
for c in [norm(x) for x in ["تهران", "ری", "پاکدشت", "رباطکریم"]]:
    sub = plants[plants.county_poly == c].copy()           # point sources: polygon county (meter location)
    tot = L1val("power_plants", None, c)
    if sub.empty or tot == 0:
        continue
    sub["w"] = sub.cap_mw.fillna(sub.cap_mw.mean() if sub.cap_mw.notna().any() else 1.0)
    sub["tCO2"] = sub.w / sub.w.sum() * tot
    pp.append(sub)
pp = pd.concat(pp)
pp["boundary"] = np.where(pp.county_poly.isin(CORE), "CORE", "METRO")
pp["cell_id"] = gd.GRID.cell_of(pp.rep_lon.values, pp.rep_lat.values)
for b in ["CORE", "METRO"]:
    q = pp[(pp.boundary == b) & (pp.cell_id >= 0)]
    layers[f"power_plants_{b}"] = q.groupby("cell_id").tCO2.sum()
pp[["name", "name:en", "county_poly", "cap_mw", "tCO2", "boundary", "rep_lon", "rep_lat"]].to_csv(OUT / "L2_power_plants.csv", index=False, encoding="utf-8-sig")
print("plants:\n", pp[["name", "county_poly", "cap_mw", "tCO2", "boundary"]].round(0).to_string(index=False))

# ============================================================ 4. road transport: network and assignment
E, N = gd.osm_roads()
E = E.copy()
E["cls"] = E.highway.astype(str).str.split(";").str[0].str.replace("_link", "", regex=False)
E["is_link"] = E.highway.astype(str).str.contains("_link")
FF = {"motorway": 90, "trunk": 70, "primary": 50, "secondary": 40, "tertiary": 30}
CAP = {"motorway": 1900, "trunk": 1600, "primary": 900, "secondary": 700, "tertiary": 500}
LANES = {"motorway": 3, "trunk": 3, "primary": 2, "secondary": 2, "tertiary": 1}


def first_num(v):
    m = re.search(r"\d+", str(v))
    return float(m.group()) if m else np.nan


E["lanes_n"] = E.lanes.map(first_num).fillna(E.cls.map(LANES)).clip(1, 6)
E.loc[E.is_link, "lanes_n"] = 1
E["vff"] = E.maxspeed.map(first_num).where(lambda s: s.between(20, 130)).fillna(E.cls.map(FF)) * 0.9
E["cap"] = E.lanes_n * E.cls.map(CAP)
E["len_km"] = E.len_m_geom / 1000.0
E = E.sort_values("cap", ascending=False, kind="mergesort").drop_duplicates(["u", "v"]).reset_index(drop=True)
node_ids = pd.Index(N.osmid.values)
nU, nV = node_ids.get_indexer(E.u), node_ids.get_indexer(E.v)
ok = (nU >= 0) & (nV >= 0)
E, nU, nV = E[ok].reset_index(drop=True), nU[ok], nV[ok]
E["t0"] = E.len_km / E.vff * 60.0
nn = len(node_ids)

# zones: up to 4 population-weighted k-means sub-zones per district
N = N.copy()
N["district_id"] = gd.district_of_points(N.lon.values, N.lat.values)
Nd = N[N.district_id.notna()]
pix = px[["lon", "lat", "pop", "vnres"]].reset_index(drop=True)
pxX, pxY = gl.utm39(pix.lon.values, pix.lat.values)
_, near = cKDTree(np.c_[pxX, pxY]).query(Nd[["X", "Y"]].values)
Nd = Nd.assign(pop_w=pix["pop"].values[near] + 1e-3, att_w=pix["pop"].values[near] + pix["vnres"].values[near] / 300.0 + 1e-3)
zones = []
for d, g in Nd.groupby("district_id"):
    k = min(4, len(g))
    pts = g[["X", "Y"]].values
    cent = pts[rng.choice(len(pts), k, replace=False, p=g.pop_w.values / g.pop_w.sum())]
    for _ in range(15):
        lab = np.argmin(((pts[:, None, :] - cent[None]) ** 2).sum(-1), axis=1)
        cent = np.array([np.average(pts[lab == i], axis=0, weights=g.pop_w.values[lab == i]) if (lab == i).any() else cent[i] for i in range(k)])
    for i in range(k):
        gi = g[lab == i]
        if gi.empty:
            continue
        zones.append(dict(district_id=d, zx=cent[i][0], zy=cent[i][1], pw=gi.pop_w.sum(), aw=gi.att_w.sum(),
                          nodes=node_ids.get_indexer(gi.osmid.values)))
Z = pd.DataFrame(zones)
Z["pshare"] = Z.pw / Z.groupby("district_id").pw.transform("sum")
Z["ashare"] = Z.aw / Z.groupby("district_id").aw.transform("sum")
nz = len(Z)
vz = np.arange(nn, nn + nz)
cu, cv, ct = [], [], []
for zi, z in Z.iterrows():
    cand = z.nodes
    dd = np.hypot(N.X.values[cand] - z.zx, N.Y.values[cand] - z.zy)
    for j in np.argsort(dd)[:3]:
        t = dd[j] / 1000 / 15 * 60
        cu += [vz[zi], cand[j]]; cv += [cand[j], vz[zi]]; ct += [t, t]
cu, cv, ct = np.array(cu), np.array(cv), np.array(ct)

od = pd.read_csv(PREP / "OD_gravity_typical_day.csv")
od["pcu_day"] = od.veh_trips_private_car + od.veh_trips_taxi_app + 0.5 * od.veh_trips_motorcycle
Dday = np.zeros((nz, nz))
for _, r in od.iterrows():
    oz = Z.index[Z.district_id == r.origin]; dz = Z.index[Z.district_id == r.destination]
    Dday[np.ix_(oz, dz)] += r.pcu_day * np.outer(Z.pshare[oz], Z.ashare[dz])

ne = len(E)
U_all = np.r_[nU, cu]; V_all = np.r_[nV, cv]
t0_all = np.r_[E.t0.values, ct]
cap_all = np.r_[E.cap.values, np.full(len(ct), 1e9)]
eid = {(a, b): i for i, (a, b) in enumerate(zip(U_all, V_all))}
NT = nn + nz


def bpr(x):
    return t0_all * (1 + 0.15 * (x / cap_all) ** 4)


def aon(times, Dz):
    Gm = csr_matrix((times + 1e-6, (U_all, V_all)), shape=(NT, NT))
    _, pred = dijkstra(Gm, directed=True, indices=vz, return_predecessors=True)
    y = np.zeros(len(U_all))
    for oi in range(nz):
        pr = pred[oi]
        for di in range(nz):
            q = Dz[oi, di]
            if q <= 0 or oi == di:
                continue
            n = vz[di]
            while n != vz[oi] and n >= 0:
                p = pr[n]
                if p < 0:
                    break
                y[eid[(p, n)]] += q
                n = p
    return y


def assign(Dz, iters=40):
    x = aon(t0_all, Dz); gaps = []
    for _ in range(iters):
        tx = bpr(x); y = aon(tx, Dz); d = y - x
        gaps.append(float((tx * (x - y)).sum() / (tx * x).sum()))
        lo, hi = 0.0, 1.0
        for _ in range(30):
            m = (lo + hi) / 2
            if (bpr(x + m * d) * d).sum() > 0:
                hi = m
            else:
                lo = m
        x = x + lo * d
    return x, gaps


# district of every edge (midpoint) and reported peak speeds
E["district_id"] = gd.district_of_points(E.mid_lon.values, E.mid_lat.values)
rep = pd.read_csv(IN / "district_transport_1403.csv").set_index("district_id").peak_speed_kmh


def district_speeds(x):
    v_peak = E.len_km.values / (bpr(x)[:ne] / 60.0)
    vkt = x[:ne] * E.len_km.values
    df = pd.DataFrame(dict(d=E.district_id.values, vkt=vkt, inv=vkt / np.clip(v_peak, 1, None)))
    df = df[df.d.notna()]
    g = df.groupby("d")
    sp = g.vkt.sum() / g.inv.sum()
    city = df.vkt.sum() / df.inv.sum()
    return sp, city, v_peak


PEAK = 0.085
calib = []
if OPT["calibrate_peak"]:
    lo, hi = 0.005, 0.12
    for it in range(7):                        # bisection on log mean ratio model/reported (decreasing in PEAK)
        mid = np.sqrt(lo * hi)
        x_, gp = assign(Dday * mid, iters=15)
        sp, city, _ = district_speeds(x_)
        lr = float(np.mean(np.log(sp / rep.loc[sp.index])))
        calib.append(dict(peak_factor=mid, log_ratio=lr, city_speed=city, gap=gp[-1]))
        print(f"  calibration {it}: peak factor {mid:.4f} -> city peak speed {city:.1f} km/h, mean log(model/reported) {lr:+.3f}")
        if lr > 0:
            lo = mid
        else:
            hi = mid
    PEAK = float(np.sqrt(lo * hi))
    pd.DataFrame(calib).to_csv(OUT / "L2_peak_calibration.csv", index=False)
x, gaps = assign(Dday * PEAK, iters=40)
print(f"assignment (peak factor {PEAK:.4f}): {len(gaps)} Frank-Wolfe iterations, relative gap {gaps[0]:.3f} -> {gaps[-1]:.4f}")
sp, city_speed, v_peak = district_speeds(x)
E["vol_peak"] = x[:ne]
E["t_peak"] = bpr(x)[:ne]
E["v_peak"] = v_peak
E["vc"] = E.vol_peak / E.cap
E["v_day"] = 1 / (0.35 / E.v_peak + 0.65 / (0.85 * E.vff))

from speed_fuel import fuel_rel  # noqa: E402

core_polys = [p for c in CORE for p in gd.counties().set_index("cname").loc[c, "polys"]]
E["in_core"] = gl.points_in_polys(E.mid_lon.values, E.mid_lat.values, core_polys)
if OPT["statistical_counties"]:
    E["in_core"] |= E.district_id.notna().values
E["in_city"] = E.district_id.notna()
E["w_od"] = E.vol_peak * E.len_km * fuel_rel(E.v_day)
E["w_bg"] = E.cap * E.len_km * fuel_rel(0.85 * E.vff)

# closure ratio alpha
odsum = pd.read_csv(PREP / "OD_summary.csv", index_col=0)["value"]
FC_CAR, FC_MOTO = 0.095, 0.035   # L/km gasoline-equivalent; ASSUMPTION 9.5 L/100 km real-world (Hassani & Maleki 2022)
od_litres_day = (odsum["VKT_typical_day_private_car"] + odsum["VKT_typical_day_taxi_app"]) * FC_CAR + odsum["VKT_typical_day_motorcycle"] * FC_MOTO
gas_c = L1val("road_transport", "gasoline")
litres_day_L1 = lines.loc[(lines.sector == "road_transport") & (lines.subsector == "gasoline"), "activity"].sum() * 1e6 / C["days"]
cng_Mm3 = lines.loc[(lines.sector == "road_transport") & (lines.subsector == "CNG"), "activity"].sum()
cng_leq_day = cng_Mm3 * 1e6 * 34.5 / (0.74 * 44.3) / C["days"]          # m3 x MJ/m3 / (MJ per L gasoline)
denom = litres_day_L1 + (cng_leq_day if OPT["alpha_energy_basis"] else 0.0)
alpha_raw = float(od_litres_day / denom)
alpha = float(np.clip(alpha_raw, 0.05, 0.95))
print(f"closure: OD explains {alpha_raw:.1%} of light-duty fuel sold in CORE (gasoline {litres_day_L1 / 1e6:.2f} ML/d"
      f"{' + CNG %.2f ML-eq/d' % (cng_leq_day / 1e6) if OPT['alpha_energy_basis'] else ''})")
# sensitivity of alpha to the real-world fuel economy (reported, not used)
alpha_sens = {fc: float((odsum['VKT_typical_day_private_car'] + odsum['VKT_typical_day_taxi_app']) * fc / 100 + odsum['VKT_typical_day_motorcycle'] * FC_MOTO) / denom
              for fc in (8.0, 9.5, 11.0, 12.5)}

light = gas_c + L1val("road_transport", "CNG")
core_e = E[E.in_core]
road_link = pd.Series(0.0, index=E.index)
road_link[core_e.index] += light * (alpha * core_e.w_od / core_e.w_od.sum() + (1 - alpha) * core_e.w_bg / core_e.w_bg.sum())
heavy = core_e[core_e.cls.isin(["motorway", "trunk", "primary"])]
road_link[heavy.index] += L1val("road_transport", "diesel_heavy_other") * heavy.w_bg / heavy.w_bg.sum()
busl = E[E.in_city & E.cls.isin(["primary", "secondary"])]
road_link[busl.index] += L1val("road_transport", "diesel_municipal_bus") * busl.len_km / busl.len_km.sum()
E["tCO2_year"] = road_link.values
E["tCO2_per_km"] = E.tCO2_year / E.len_km
pos = E[E.tCO2_year > 0]
layers["road_transport"] = frac_dicts_to_cells(pos.cell_frac, pos.tCO2_year)
print("road allocated:", round(layers["road_transport"].sum() / 1e6, 2), "Mt of", round(road_link.sum() / 1e6, 2))

spd = pd.concat([sp.rename("model_peak_kmh"), rep.rename("reported_peak_kmh")], axis=1)
speed_r = spd.corr(method="spearman").iloc[0, 1]
speed_mape = float((spd.model_peak_kmh / spd.reported_peak_kmh - 1).abs().mean())
print(f"traffic check: city peak speed {city_speed:.1f} km/h; reported district peak speeds mean {rep.mean():.1f}; "
      f"district Spearman r = {speed_r:.2f}; mean abs. % error {speed_mape:.0%}")

# ============================================================ 5. assemble grid, districts, months
Gx = G[["cell_id", "row", "col", "lon", "lat", "cell_area_m2"]].copy()
for k, s in layers.items():
    Gx[k] = Gx.cell_id.map(s).fillna(0.0)
SECT = list(layers.keys())
Gx["total_CORE"] = Gx[[k for k in SECT if k != "power_plants_METRO"]].sum(axis=1)
Gx["total_METRO"] = Gx[SECT].sum(axis=1)
mshare = {"buildings_residential": prof.residential_gas_share.values, "buildings_commercial": prof.commercial_gas_share.values,
          "road_transport": prof.gasoline_share.values, "industry": prof.flat_share.values,
          "power_plants_CORE": prof.flat_share.values, "power_plants_METRO": prof.flat_share.values}
for m in range(12):
    Gx[f"m{m + 1:02d}"] = sum(Gx[k] * mshare[k][m] for k in SECT if k != "power_plants_METRO")

cols = SECT + ["total_CORE"] + [f"m{m + 1:02d}" for m in range(12)]
dd = FR.merge(Gx[["cell_id"] + cols], on="cell_id")
for c in cols:
    dd[c] = dd[c] * dd.frac_of_cell
Dt = dd.groupby("district_id")[cols].sum().reset_index()
dpop = pd.read_csv(PREP / "districts.csv")[["district_id", "district", "population"]]
Dt = D[["district_id", "area_m2"]].merge(Dt, on="district_id").merge(dpop, on="district_id")
Dt["area_km2"] = Dt.area_m2 / 1e6
Dt["t_per_km2"] = Dt.total_CORE / Dt.area_km2
Dt["t_per_capita"] = Dt.total_CORE / Dt.population
Dt = Dt.drop(columns=["power_plants_METRO", "area_m2"], errors="ignore")

Gx.to_csv(OUT / f"L2_grid_1km_{YEAR}.csv", index=False)
Dt.round(3).to_csv(OUT / f"L2_districts22_{YEAR}.csv", index=False, encoding="utf-8-sig")
spd.round(1).to_csv(OUT / "L2_traffic_speed_check.csv", encoding="utf-8-sig")
E[E.tCO2_year > 0][["u", "v", "highway", "name", "lanes_n", "vff", "cap", "vol_peak", "v_peak", "vc", "v_day", "len_km",
                    "tCO2_year", "tCO2_per_km", "mid_lon", "mid_lat", "district_id"]].to_csv(OUT / f"L2_road_links_{YEAR}.csv", index=False)

summary = dict(year=YEAR, options=OPT, core_total_Mt=round(Gx.total_CORE.sum() / 1e6, 3), metro_total_Mt=round(Gx.total_METRO.sum() / 1e6, 3),
               L1_CORE_total_Mt=round(float(lines.loc[(lines.scope.astype(str) == "1") & ~lines.boundary.str.startswith("METRO"), "tCO2_central"].sum()) / 1e6, 3),
               inside_22_districts_Mt=round(Dt.total_CORE.sum() / 1e6, 3),
               by_sector_inside_22_districts_Mt={k: round(Dt[k].sum() / 1e6, 3) for k in SECT if k in Dt},
               closure_alpha=round(alpha, 3), closure_alpha_raw=round(alpha_raw, 3),
               closure_alpha_by_fuel_economy_L100km={str(k): round(v, 3) for k, v in alpha_sens.items()},
               peak_factor=round(PEAK, 4), assignment_relative_gap=round(gaps[-1], 4),
               modelled_peak_speed_kmh=round(float(city_speed), 1), reported_district_peak_speed_mean=round(float(rep.mean()), 1),
               district_speed_spearman=round(float(speed_r), 2), district_speed_mean_abs_pct_error=round(speed_mape, 3),
               zones=int(nz), links=int(ne), buildings_off_grid_Mt=round(log["buildings_off_grid_Mt"], 3),
               # mass of each CORE sector that falls outside the 1 km grid window (south of Rey county), i.e. outside
               # the map and outside the 22 districts; L1 total = grid total + these lines
               off_grid_by_sector_Mt={k: round((L1val(*key) - float(Gx[k].sum())) / 1e6, 3) for k, key in
                                      {"buildings_residential": ("buildings", "residential"),
                                       "buildings_commercial": ("buildings", "commercial_public"),
                                       "industry": ("industry",), "road_transport": ("road_transport",)}.items()},
               power_plants_CORE_off_grid_Mt=round((L1val("power_plants") - float(Gx.power_plants_CORE.sum() + Gx.power_plants_METRO.sum())) / 1e6, 3))
(OUT / "L2_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in summary.items() if k != "options"}, ensure_ascii=False, indent=1))

# ============================================================ 6. state for the L4 scenario engine
Lsel = E[E.in_core | E.in_city]
r_, c_, v_ = [], [], []
cell_pos = pd.Index(Gx.cell_id.values)
for i, d in zip(Lsel.index, Lsel.cell_frac):
    for k, f in d.items():
        r_.append(i); c_.append(cell_pos.get_loc(k)); v_.append(f)
L2C = coo_matrix((v_, (r_, c_)), shape=(len(E), len(Gx))).tocsr()
state = dict(year=YEAR, options=OPT, U_all=U_all, V_all=V_all, t0_all=t0_all, cap_all=cap_all, NT=NT, vz=vz, nz=nz, ne=ne,
             Dz=Dday * PEAK, zone_district=Z.district_id.values, eid=eid,
             E=E[["cls", "len_km", "vff", "cap", "in_core", "in_city", "vol_peak", "v_day", "district_id"]].copy(),
             alpha=alpha, L2C=L2C, cell_ids=Gx.cell_id.values, layers={k: Gx[k].values for k in SECT}, prof=prof, frac=FR,
             L1={"gasoline": gas_c, "CNG": L1val("road_transport", "CNG"), "heavy": L1val("road_transport", "diesel_heavy_other"),
                 "bus": L1val("road_transport", "diesel_municipal_bus")},
             fuel=dict(FC_CAR=FC_CAR, FC_MOTO=FC_MOTO, PEAK=PEAK))
with open(OUT / f"L2_state_{YEAR}.pkl", "wb") as fh:
    pickle.dump(state, fh)
print("written to", OUT)

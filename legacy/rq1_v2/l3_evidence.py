"""Layer 3 (L3) - Dempster-Shafer fusion of independent evidence and the evidence for hypothesis 1 (RQ1 v2, geo_lite).

Run after l2_allocate.py:   TEHRAN_YEAR=1403 python l3_evidence.py      -> outputs/<variant>/<year>/L3/

1. Frame: 22 districts x Gregorian months April-December (all sources overlap); the L2 inventory is converted from
   Jalali to Gregorian months day by day.
2. Hotspot classes {L, M, H} per district by Dempster-Shafer fusion of six sources (INV, ODIAC, EDGAR, TROPOMI NO2,
   station NO2, VIIRS). BPA = fuzzy membership of the district's percentile rank, discounted by a prior reliability r;
   a missing source = full ignorance. Combination: Xiao (2019); conflict K from the classical Dempster rule; the simple
   average of the BPAs is kept as the plain baseline. Robustness: leave one source out, and 1,000 draws of r +- 0.15.
3. Evidence for H1: (a) spatial - Spearman correlation of district emission density with TROPOMI NO2 after a 2 km
   Gaussian "what the satellite sees" smoothing (0-8 km reported), for the fused inventory, single-domain alternatives
   (travel-demand model alone; energy totals spread by population) and global inventories; (b) seasonal - city monthly
   pattern against NO2. Bootstrap ranges describe uncertainty; they are not hypothesis tests.
"""
import json

import numpy as np
import pandas as pd
from scipy.ndimage import gaussian_filter
from scipy.stats import spearmanr

import geo_lite as gl
import geodata as gd
from speed_fuel import fuel_rel
from year_config import YEAR, C, IN, out, month_days

L2, OUT = out("L2"), out("L3")
GY = C["greg_year"]
MONTHS = [4, 5, 6, 7, 8, 9, 10, 11, 12]
START = pd.Timestamp(C["start"])
MD = month_days()


def jdate(m, d):
    return START + pd.Timedelta(days=sum(MD[: m - 1]) + d - 1)


# ============================================================ district x Gregorian month table
dist = pd.read_csv(L2 / f"L2_districts22_{YEAR}.csv")
D = gd.districts().set_index("district_id")
area = D.area_m2 / 1e6
ids = sorted(dist.district_id)
rows = []
for _, r in dist.iterrows():
    for m in range(1, 13):
        per_day = r[f"m{m:02d}"] / MD[m - 1]
        for d in range(1, MD[m - 1] + 1):
            dt_ = jdate(m, d)
            rows.append((r.district_id, dt_.month, dt_.year, per_day))
inv = pd.DataFrame(rows, columns=["district_id", "gm", "gy", "INV"])
inv = inv[inv.gy == GY].groupby(["district_id", "gm"])[["INV"]].sum().reset_index()

sat = pd.read_csv(IN / C["satellite"])
sat["gm"] = sat.month_gregorian.str[-2:].astype(int)
sat = sat[sat.month_gregorian.str.startswith(str(GY))][["district_id", "gm", "odiac_tCO2", "no2_mol_m2", "viirs_radiance"]]
ed = pd.read_csv(IN / C["edgar_districts"]).groupby(["district", "month"]).tCO2.sum().reset_index()
ed.columns = ["district_id", "gm", "EDGAR"]

air = pd.read_csv(IN / C["air_daily"])
air = air[(air.year == YEAR) & (air.pollutant == "NO2")].copy()
air["date"] = [jdate(m, d) for m, d in zip(air.month, air.day)]
air["gm"], air["gy"] = air.date.dt.month, air.date.dt.year
st = pd.read_csv(IN / "L3" / "monitoring_points.csv")
st = st[st.id.str.startswith("AQ") & st.latitude.notna()][["name", "latitude", "longitude"]].copy()
st["district_id"] = gd.district_of_points(st.longitude.values, st.latitude.values)
air = air.merge(st[["name", "district_id"]], left_on="station", right_on="name", how="inner")
stm = air[air.gy == GY].groupby(["station", "district_id", "gm"]).agg(no2=("daily_mean", "mean"), n=("daily_mean", "size")).reset_index()
stm = stm[stm.n >= 15]
grd = stm.groupby(["district_id", "gm"]).no2.mean().rename("NO2_GRD").reset_index()

T = pd.DataFrame([(d, m) for d in ids for m in MONTHS], columns=["district_id", "gm"])
for t in [inv, sat, ed, grd]:
    T = T.merge(t, on=["district_id", "gm"], how="left")
T = T.rename(columns={"odiac_tCO2": "ODIAC", "no2_mol_m2": "NO2_SAT", "viirs_radiance": "VIIRS"})
T["area_km2"] = T.district_id.map(area)
for c in ["INV", "ODIAC", "EDGAR"]:
    T[c + "_dens"] = T[c] / T.area_km2
T.to_csv(OUT / f"L3_district_month_AprDec{GY}.csv", index=False, encoding="utf-8-sig")

# ============================================================ A. spatial DS fusion (as v1)
SRC = {
    "INV": ("INV_dens", 0.80, "sector-resolved, mass-balanced to the year's energy statistics"),
    "ODIAC": ("ODIAC_dens", 0.60, "1 km but spatialised by night lights; no sectors"),
    "EDGAR": ("EDGAR_dens", 0.40, "0.1 deg cells smear across districts"),
    "NO2_SAT": ("NO2_SAT", 0.60, "independent observation; ~3.5x5.5 km pixels, affected by transport of air"),
    "NO2_GRD": ("NO2_GRD", 0.70, "direct measurement, but one point per district"),
    "VIIRS": ("VIIRS", 0.30, "activity proxy only; shares inputs with ODIAC"),
}
HAS_ODIAC = all((C["odiac_dir"] / f"ODIAC_Tehran_{GY}_{m:02d}_tC.tif").exists() for m in MONTHS) and T.ODIAC.notna().any()
if not HAS_ODIAC:
    print(f"NOTE: ODIAC {GY} not available -> DS fusion and H1 tests run without ODIAC")
    SRC.pop("ODIAC")
A = T.groupby("district_id")[[v[0] for v in SRC.values()]].mean()
grd_cov = T.groupby("district_id").NO2_GRD.count() / len(MONTHS)
H = ["L", "M", "H"]


def bpa_from_rank(p, r):
    mu_l = np.clip(1 - p / 0.5, 0, 1); mu_h = np.clip((p - 0.5) / 0.5, 0, 1); mu_m = 1 - mu_l - mu_h
    return np.array([r * mu_l, r * mu_m, r * mu_h, 1 - r])


def bpas(sources, rel=None):
    out_ = {}
    for s in sources:
        col, r, _ = SRC[s]
        if rel is not None:
            r = rel[s]
        v = A[col]
        p = v.rank(pct=True, method="average")
        p = (p - p.min()) / (p.max() - p.min())
        for d in ids:
            if pd.isna(v.get(d)):
                out_[(s, d)] = np.array([0, 0, 0, 1.0])
            else:
                rr = r * (grd_cov.get(d, 0) if s == "NO2_GRD" else 1.0)
                out_[(s, d)] = bpa_from_rank(p[d], rr)
    return out_


def dempster(m1, m2):
    s1, t1 = m1[:3], m1[3]; s2, t2 = m2[:3], m2[3]
    agree = s1 * s2 + s1 * t2 + t1 * s2
    theta = t1 * t2
    K = s1.sum() * s2.sum() - (s1 * s2).sum()
    if K >= 1 - 1e-12:
        return np.array([0, 0, 0, 1.0]), 1.0
    return np.r_[agree, theta] / (1 - K), K


def bjs(m1, m2):
    eps = 1e-12
    a, b = m1 + eps, m2 + eps
    mid = (a + b) / 2
    return 0.5 * (a * np.log2(a / mid)).sum() + 0.5 * (b * np.log2(b / mid)).sum()


def deng_entropy(m):
    card = np.array([1, 1, 1, 3])
    m = np.where(m > 0, m, 1e-12)
    return -(m * np.log2(m / (2 ** card - 1))).sum()


def fuse(sources, method, rel=None):
    B = bpas(sources, rel)
    res = {}
    for d in ids:
        ms = [B[(s, d)] for s in sources]
        if method == "dempster":
            c, prod = ms[0], 1.0
            for m in ms[1:]:
                c, k = dempster(c, m); prod *= (1 - k)
            res[d] = dict(m=c, K=1 - prod, w=None)
        elif method == "xiao":
            n = len(ms)
            Dm = np.array([[bjs(ms[i], ms[j]) for j in range(n)] for i in range(n)])
            avg = Dm.sum(1) / max(n - 1, 1)
            sup = 1 / np.maximum(avg, 1e-9)
            crd = sup / sup.sum()
            iv = np.exp([deng_entropy(m) for m in ms]); iv = iv / iv.sum()
            w = crd * iv; w = w / w.sum()
            wae = (np.array(ms) * w[:, None]).sum(0)
            c = wae
            for _ in range(n - 1):
                c, _k = dempster(c, wae)
            res[d] = dict(m=c, K=None, w=dict(zip(sources, w.round(3))))
        elif method == "average":
            res[d] = dict(m=np.mean(ms, axis=0), K=None, w=None)
        elif method == "bayes":
            pr = np.ones(3)
            for m in ms:
                pr *= m[:3] + m[3] / 3
            res[d] = dict(m=np.r_[pr / pr.sum(), 0.0], K=None, w=None)
    return res


def classify(m):
    bel = m[:3]; pl = m[:3] + m[3]
    cls = H[int(np.argmax(bel))]
    if bel.max() < 0.5 or (pl - bel).max() > 0.4:
        return cls, "ambiguous"
    return cls, "confident"


ALL = list(SRC)
xiao = fuse(ALL, "xiao"); demp = fuse(ALL, "dempster"); avg = fuse(ALL, "average"); bay = fuse(ALL, "bayes")
inv_only = fuse(["INV"], "average")
recs = []
for d in ids:
    mx = xiao[d]["m"]; cls, conf = classify(mx)
    recs.append(dict(district_id=d, Bel_H=mx[2], Pl_H=mx[2] + mx[3], Bel_L=mx[0], Pl_L=mx[0] + mx[3], unknown=mx[3],
                     class_DS=cls, status_DS=conf, K_dempster=demp[d]["K"], class_dempster=classify(demp[d]["m"])[0],
                     class_average=H[int(np.argmax(avg[d]["m"][:3]))], class_bayes=H[int(np.argmax(bay[d]["m"][:3]))],
                     class_INV_only=H[int(np.argmax(inv_only[d]["m"][:3]))],
                     **{f"w_{k}": v for k, v in xiao[d]["w"].items()}))
DS = pd.DataFrame(recs)

abl = []
for s in ALL:
    sub = fuse([x for x in ALL if x != s], "xiao")
    changed = sum(classify(sub[d]["m"])[0] != DS.set_index("district_id").class_DS[d] for d in ids)
    dBel = np.mean([abs(sub[d]["m"][2] - xiao[d]["m"][2]) for d in ids])
    abl.append(dict(left_out=s, districts_changing_class=int(changed), mean_abs_change_Bel_H=round(float(dBel), 3)))
abl = pd.DataFrame(abl)
agree = A.corr(method="spearman").round(2)

# ---------- D1. sensitivity of DS classes to the prior reliabilities
rs = np.random.default_rng(11)
cnt = {d: {h: 0 for h in H} for d in ids}; conf_cnt = {d: 0 for d in ids}
NDRAW = 1000
for _ in range(NDRAW):
    rel = {s: float(np.clip(SRC[s][1] + rs.uniform(-0.15, 0.15), 0.05, 0.95)) for s in ALL}
    fx = fuse(ALL, "xiao", rel)
    for d in ids:
        c_, s_ = classify(fx[d]["m"]); cnt[d][c_] += 1; conf_cnt[d] += (s_ == "confident")
sens = pd.DataFrame([dict(district_id=d, **{f"P_{h}": cnt[d][h] / NDRAW for h in H}, P_confident=conf_cnt[d] / NDRAW) for d in ids])
DS = DS.merge(sens, on="district_id")

# ============================================================ B. temporal evidence
met = pd.read_csv(IN / C["weather"]).groupby("date_local")[["wind_speed_mean_kmh", "temperature_mean_C"]].mean()
met.index = pd.to_datetime(met.index)
met = met[met.index.year == GY].groupby(met.index[met.index.year == GY].month).mean()
city = T.groupby("gm").agg(INV=("INV", "sum"), ODIAC=("ODIAC", "sum"), EDGAR=("EDGAR", "sum"),
                           NO2_SAT=("NO2_SAT", "mean"), NO2_GRD=("NO2_GRD", "median"))
city["wind_kmh"] = met.loc[MONTHS, "wind_speed_mean_kmh"].values
city["NO2_GRD_x_wind"] = city.NO2_GRD * city.wind_kmh
city["NO2_SAT_x_wind"] = city.NO2_SAT * city.wind_kmh
tcorr = city[["INV", "ODIAC", "EDGAR", "NO2_GRD", "NO2_SAT", "NO2_GRD_x_wind", "NO2_SAT_x_wind"]].corr(method="spearman").round(2)

# ============================================================ C. hypothesis 1
g = pd.read_csv(L2 / f"L2_grid_1km_{YEAR}.csv")
dsi = dist.set_index("district_id")
road_d = dsi.road_transport / area
bld_d = (dsi.buildings_residential + dsi.buildings_commercial) / area
pop_d = dsi.population / area

# D2. single-domain baselines on the grid
links = pd.read_csv(L2 / f"L2_road_links_{YEAR}.csv")
Eg, _N = gd.osm_roads()
links = links.merge(Eg[["u", "v", "cell_frac"]].drop_duplicates(["u", "v"]), on=["u", "v"], how="left")
w_tr = links.vol_peak * links.len_km * fuel_rel(links.v_day)
tr_cells = {}
for fr_, w in zip(links.cell_frac, w_tr):
    for k, f in (fr_ if isinstance(fr_, dict) else {}).items():
        tr_cells[k] = tr_cells.get(k, 0.0) + w * f
g["TRAFFIC_ONLY"] = g.cell_id.map(pd.Series(tr_cells)).fillna(0.0)
px = gd.ghsl_pixels()
pxc = px[(px.cell_id >= 0) & px.county_stat.isin([gd.norm(x) for x in ["تهران", "ری", "شمیرانات"]])]
g["ENERGY_POP"] = g.cell_id.map(pxc.groupby("cell_id")["pop"].sum()).fillna(0.0) * g.total_CORE.sum() / pxc["pop"].sum()

frc = gd.grid_fractions()[1]


def to_district(vals):
    return frc.assign(v=frc.cell_id.map(pd.Series(vals.values, index=g.cell_id)) * frc.frac_of_cell).groupby("district_id").v.sum() / area


if HAS_ODIAC:
    od_sum = None
    for m in MONTHS:
        a_, tr0, _ = gl.read_geotiff(C["odiac_dir"] / f"ODIAC_Tehran_{GY}_{m:02d}_tC.tif")
        od_sum = a_[0] if od_sum is None else od_sum + a_[0]

# ---------- C2. satellite forward operator (sigma 2 km main; 0-8 km sensitivity) with district bootstrap 95% range
ny, nx = int(g.row.max()) + 1, int(g.col.max()) + 1
odg = np.zeros((ny, nx))
if HAS_ODIAC:
    r0 = int(round((35.95 - tr0["y0"]) / (1 / 120))); c0 = int(round((tr0["x0"] - 50.85) / (1 / 120)))
    odg[r0:r0 + od_sum.shape[0], c0:c0 + od_sum.shape[1]] = od_sum
no2_d = T.groupby("district_id").NO2_SAT.mean()
fields = {"INV_fused_road+buildings+industry": g.road_transport + g.buildings_residential + g.buildings_commercial + g.industry,
          "INV_fused_all_incl_power": g.total_CORE, "road_only": g.road_transport,
          "buildings_only": g.buildings_residential + g.buildings_commercial,
          "TRAFFIC_ONLY (travel-demand model alone)": g.TRAFFIC_ONLY, "ENERGY_POP (energy totals x population)": g.ENERGY_POP}
if HAS_ODIAC:
    fields["ODIAC"] = None
fo, dvs = [], {}
BOOT = np.random.default_rng(7).integers(0, len(no2_d), size=(2000, len(no2_d)))
for name, vals in fields.items():
    if vals is None:
        Agrid = odg
    else:
        Agrid = np.zeros((ny, nx)); Agrid[g.row, g.col] = vals.values
    for sig in [0, 2, 4, 6, 8]:
        S = gaussian_filter(Agrid, sig) if sig else Agrid
        dv = to_district(pd.Series(S[g.row, g.col]))
        dvs[(name, sig)] = dv.loc[no2_d.index].values
        rho = spearmanr(dvs[(name, sig)], no2_d).correlation
        bs = [spearmanr(dvs[(name, sig)][ix], no2_d.values[ix]).correlation for ix in BOOT]
        fo.append(dict(field=name, sigma_km=sig, spearman_vs_NO2_SAT=round(rho, 2),
                       ci95_low=round(np.nanpercentile(bs, 2.5), 2), ci95_high=round(np.nanpercentile(bs, 97.5), 2)))
for name, col in [("EDGAR", "EDGAR_dens"), ("VIIRS", "VIIRS"), ("population", None)]:
    dv = (A[col] if col else pop_d).loc[no2_d.index].values
    dvs[(name, "native")] = dv
    fo.append(dict(field=name, sigma_km="native", spearman_vs_NO2_SAT=round(spearmanr(dv, no2_d).correlation, 2)))
fo = pd.DataFrame(fo)

# ============================================================ write
DS.round(3).to_csv(OUT / "L3_hotspots_DS.csv", index=False, encoding="utf-8-sig")
abl.to_csv(OUT / "L3_ablation_leave_one_source_out.csv", index=False)
agree.to_csv(OUT / "L3_source_agreement_spearman.csv")
city.round(6).to_csv(OUT / f"L3_temporal_city_AprDec{GY}.csv")
tcorr.to_csv(OUT / "L3_temporal_correlation.csv")
fo.to_csv(OUT / "L3_H1_forward_operator.csv", index=False)
(OUT / "L3_sources.json").write_text(json.dumps({s: dict(column=v[0], prior_reliability=v[1], reason=v[2]) for s, v in SRC.items()},
                                                ensure_ascii=False, indent=2), encoding="utf-8")

pd.set_option("display.width", 220)
print("Source agreement:\n", agree, "\n")
print(DS[["district_id", "class_DS", "status_DS", "Bel_H", "K_dempster", "class_average", "class_bayes", "class_INV_only", "P_H", "P_confident"]].round(2).to_string(index=False), "\n")
print("Ablation:\n", abl.to_string(index=False), "\n")
print("Temporal:\n", tcorr.loc[["INV", "EDGAR", "ODIAC"], ["NO2_SAT", "NO2_GRD", "NO2_SAT_x_wind"]], "\n")
print("Forward operator (sigma 2):\n", fo[fo.sigma_km.isin([2, "native"])].to_string(index=False), "\n")

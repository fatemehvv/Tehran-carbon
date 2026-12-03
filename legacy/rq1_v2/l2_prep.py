"""L2 preparation (per year and variant): district population, doubly-constrained gravity OD, vehicle trips.

Run:  TEHRAN_YEAR=1403 RQ1_VARIANT=v2 python l2_prep.py      -> outputs/<variant>/<year>/L2prep/
Inputs: inputs/district_trips_by_year.csv (TR09 by year), inputs/city_transport_by_year.csv (TR11/TR13/trips),
        inputs/district_transport_1403.csv (density 1403, peak speed 1403), districts geometry.

v2 changes against v1
  * year_specific_transport: production/attraction, trip-length target and mode shares of the modelled year
    (1402 uses the TR09 sheet "1402", which the municipality republished unchanged from 1401).
  * scale_od_to_total_trips: TR09 counts RESIDENT trips (8.6 M/day in 1403). All intra-city trips are 21.0 M/day
    (1402: 20.27 M). The gravity pattern is kept, the matrix is scaled to the city total, so vehicle-km and the fuel
    closure are computed on the full demand. (v1: 8.6 M -> resident OD explained only ~25 % of fuel.)
"""
import numpy as np
import pandas as pd

import geo_lite as gl
import geodata as gd
from year_config import IN, YEAR, C, OPT, CITY, out

OUT = out("L2prep")
D = gd.districts()
ids = D.district_id.values

# ---------------------------------------------------------------- population (density 1403 x polygon area)
dt = pd.read_csv(IN / "district_transport_1403.csv")[["district_id", "district", "density_person_per_hectare", "peak_speed_kmh",
                                                     "centroid_lon", "centroid_lat"]]
dt = dt.merge(D[["district_id", "area_m2"]], on="district_id")
dt["population"] = dt.density_person_per_hectare * dt.area_m2 / 1e4
print(f"population (density 1403 x area): {dt.population.sum() / 1e6:.2f} M  [density is 1403 for both years: no 1402 table]")

# ---------------------------------------------------------------- trips of the year
tr = pd.read_csv(IN / "district_trips_by_year.csv")
tr = tr[tr.year_sh == C["trips_sheet"]].set_index("district_id").loc[ids]
P = tr.production_resident_trips.values.astype(float)
A = tr.attraction_resident_trips.values.astype(float)
A = A * P.sum() / A.sum()
resident_total = P.sum()
city_total = CITY["total_intracity_person_trips_M"] * 1e6
scale = city_total / resident_total if OPT["scale_od_to_total_trips"] else 1.0
print(f"trips sheet {C['trips_sheet']}: resident productions {resident_total / 1e6:.2f} M/day; city total {city_total / 1e6:.2f} M/day;"
      f" OD scale factor {scale:.3f}")

# ---------------------------------------------------------------- distances (UTM, representative points)
x, y = gl.utm39(D.rep_lon.values, D.rep_lat.values)
Dk = np.hypot(x[:, None] - x[None, :], y[:, None] - y[None, :]) / 1000.0
CIRCUITY = 1.3
Dr = Dk * CIRCUITY
r_eq = np.sqrt(D.area_m2.values / np.pi) / 1000.0
np.fill_diagonal(Dr, 0.5 * r_eq * CIRCUITY)


def gravity(beta, iters=200):
    F = np.exp(-beta * Dr)
    a = np.ones(len(P)); b = np.ones(len(A))
    for _ in range(iters):
        a = 1 / (F @ (b * A)); b = 1 / (F.T @ (a * P))
    return (a * P)[:, None] * (b * A)[None, :] * F


TARGET_KM = float(CITY["mean_trip_length_km"])
betas = np.linspace(0.02, 0.4, 381)
mtl = np.array([(gravity(bb) * Dr).sum() / P.sum() for bb in betas])
beta = betas[np.argmin(abs(mtl - TARGET_KM))]
T = gravity(beta) * scale
print(f"gravity beta={beta:.3f}/km -> mean trip length {(T * Dr).sum() / T.sum():.2f} km (target {TARGET_KM}); "
      f"intrazonal {np.trace(T) / T.sum():.1%}")

MODES = {"private_car": (CITY["share_private_car"], 1.4), "taxi_app": (CITY["share_taxi_app"], 1.6),
         "motorcycle": (CITY["share_motorcycle"], 1.1)}          # occupancy = ASSUMPTION (persons per vehicle)
rows = []
for i, o in enumerate(ids):
    for j, d in enumerate(ids):
        r = dict(origin=o, destination=d, dist_km=Dr[i, j], person_trips=T[i, j])
        for m, (sh, occ) in MODES.items():
            r[f"veh_trips_{m}"] = T[i, j] * sh / occ
        rows.append(r)
od = pd.DataFrame(rows)
od.to_csv(OUT / "OD_gravity_typical_day.csv", index=False)
vkt = {m: (od[f"veh_trips_{m}"] * od.dist_km).sum() for m in MODES}
dt.to_csv(OUT / "districts.csv", index=False, encoding="utf-8-sig")
summ = dict(year=YEAR, trips_sheet=C["trips_sheet"], beta_per_km=beta, circuity=CIRCUITY, target_trip_km=TARGET_KM,
            mean_trip_km=(T * Dr).sum() / T.sum(), resident_trips_M=resident_total / 1e6, od_total_trips_M=T.sum() / 1e6,
            od_scale=scale, **{f"share_{m}": v[0] for m, v in MODES.items()}, **{f"VKT_typical_day_{m}": v for m, v in vkt.items()})
pd.Series(summ).to_csv(OUT / "OD_summary.csv", header=["value"])
print("vehicle-km per typical day:", {m: f"{v / 1e6:.1f} M" for m, v in vkt.items()})

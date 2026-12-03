"""District x Gregorian-month satellite table for a year other than 1403 (same columns as the 1403 table), geo_lite version.
Inputs : inputs/L3/raw_<year>/Tehran_NO2_Monthly_<year>.csv, Tehran_VIIRS_Monthly_<year>.csv (GEE exports),
         optional ODIAC crops in C["odiac_dir"] named ODIAC_Tehran_YYYY_MM_tC.tif (any 1/120-degree crop aligned to L0).
ODIAC tC per cell -> districts with the L0 cell/district area fractions, x 44/12 -> tCO2.
Run: TEHRAN_YEAR=1402 python prep_satellite_year.py
For 1402 you only need to drop the ODIAC 2023 monthly crops (Apr-Dec 2023, same window as the 2024 crops) into
inputs/odiac_2023/ and re-run this script; L3 then uses ODIAC automatically."""
import re
import numpy as np
import pandas as pd

import geo_lite as gl
import geodata as gd
from year_config import IN, YEAR, C

raw = IN / "L3" / f"raw_{YEAR}"
no2 = pd.read_csv(raw / f"Tehran_NO2_Monthly_{YEAR}.csv")[["district_id", "month_gregorian", "no2_mol_m2", "valid_observation_count"]]
vi = pd.read_csv(raw / f"Tehran_VIIRS_Monthly_{YEAR}.csv")[["district_id", "month_gregorian", "radiance", "valid_pixel_fraction"]]
vi = vi.rename(columns={"radiance": "viirs_radiance", "valid_pixel_fraction": "viirs_valid_pixel_fraction"})
T = no2.merge(vi, on=["district_id", "month_gregorian"], how="outer")
G, fr = gd.grid_fractions()
fr = fr.merge(G[["cell_id", "row", "col"]], on="cell_id")
rows, tot = [], []
files = sorted(C["odiac_dir"].glob("ODIAC_Tehran_*_tC.tif")) if C["odiac_dir"].exists() else []
for f in files:
    y, m = map(int, re.findall(r"(\d{4})_(\d{2})", f.name)[0])
    a, t, nod = gl.read_geotiff(f)
    a = a[0]
    if nod is not None:
        a = np.where(a == nod, 0, a)
    r0 = int(round((35.95 - t["y0"]) / (1 / 120))); c0 = int(round((t["x0"] - 50.85) / (1 / 120)))
    assert abs(t["dx"] - 1 / 120) < 1e-9 and abs((t["x0"] - 50.85) * 120 - c0) < 1e-6, "crop not aligned to the L0 grid"
    rr, cc = fr.row.values - r0, fr.col.values - c0
    ok = (rr >= 0) & (rr < a.shape[0]) & (cc >= 0) & (cc < a.shape[1])
    v = np.zeros(len(fr)); v[ok] = a[rr[ok], cc[ok]] * fr.frac_of_cell.values[ok]
    d = pd.Series(v, index=fr.district_id).groupby(level=0).sum() * 44 / 12
    for k, val in d.items():
        rows.append(dict(district_id=k, month_gregorian=f"{y}-{m:02d}", odiac_tCO2=val))
    tot.append(dict(month_gregorian=f"{y}-{m:02d}", odiac_tCO2=d.sum()))
if rows:
    T = T.merge(pd.DataFrame(rows), on=["district_id", "month_gregorian"], how="left")
    pd.DataFrame(tot).to_csv(IN / C["odiac_totals"], index=False)
else:
    T["odiac_tCO2"] = np.nan
    print("NOTE: no ODIAC crops found in", C["odiac_dir"], "-> ODIAC column left empty")
T.to_csv(IN / C["satellite"], index=False)
print(IN / C["satellite"], T.shape, T.month_gregorian.min(), T.month_gregorian.max())

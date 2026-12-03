"""EDGAR 2025 monthly CO2 (4 sectors, 0.1 deg) -> 22 districts by the area share of each EDGAR cell inside each district.
Run: TEHRAN_YEAR=1402 python prep_edgar_districts.py      (writes inputs/EDGAR_Districts22_<greg>_monthly.csv)
Input, either of:
  (a) the four EDGAR netCDF files bkl_<SECTOR>_EDGAR_2025_GHG_CO2_<greg>_bkl_<SECTOR>_emi.nc in C["edgar_dir"]
      (needs xarray + netCDF4), or
  (b) a long table EDGAR_CO2_Tehran_<greg>_long.csv (time, lat, lon, emissions, sector) in the same folder.
EDGAR cell values are tonnes CO2 per cell per month; lat/lon are cell centres."""
import numpy as np
import pandas as pd

import geo_lite as gl
import geodata as gd
from year_config import IN, C

SECTORS = ["BUILDINGS", "IND_COMBUSTION", "POWER_INDUSTRY", "TRANSPORT"]
g = C["edgar_nc_year"]
longf = C["edgar_dir"] / f"EDGAR_CO2_Tehran_{g}_long.csv"
if longf.exists():
    e = pd.read_csv(longf)
    e["sector"] = e.sector.str.replace("bkl_", "", regex=False)
    e["month"] = pd.to_datetime(e.time).dt.month
else:
    import xarray as xr
    parts = []
    for s in SECTORS:
        ds = xr.open_dataset(C["edgar_dir"] / f"bkl_{s}_EDGAR_2025_GHG_CO2_{g}_bkl_{s}_emi.nc")
        df = ds.emissions.sel(lat=slice(35.0, 36.3), lon=slice(50.5, 52.3)).to_dataframe().reset_index()
        df["sector"] = s; df["month"] = pd.to_datetime(df.time).dt.month
        parts.append(df[["lat", "lon", "month", "sector", "emissions"]])
    e = pd.concat(parts)
e["lat"] = e.lat.round(2); e["lon"] = e.lon.round(2)
lats, lons = np.sort(e.lat.unique()), np.sort(e.lon.unique())
grid = gl.Grid(lons.min() - 0.05, lats.min() - 0.05, lons.max() + 0.05, lats.max() + 0.05, 0.1)
rows = []
for _, d in gd.districts().iterrows():
    for cid, a in grid.polygon_cell_areas(d.polys).items():
        r, c = divmod(cid, grid.nx)
        rows.append((d.district_id, round(grid.n - (r + 0.5) * 0.1, 2), round(grid.w + (c + 0.5) * 0.1, 2), a / grid.cell_area_m2(r, c)))
F = pd.DataFrame(rows, columns=["district", "lat", "lon", "frac"])
m = e.merge(F, on=["lat", "lon"])
m["tCO2"] = m.emissions * m.frac
out = m.groupby(["sector", "district", "month"]).tCO2.sum().reset_index()
f = IN / f"EDGAR_Districts22_{g}_monthly.csv"
out.to_csv(f, index=False)
print(f.name, (out.groupby("sector").tCO2.sum() / 1e6).round(3).to_dict(), "total Mt", round(out.tCO2.sum() / 1e6, 3))

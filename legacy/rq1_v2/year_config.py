"""Per-year settings and model options shared by all layers (RQ1 v2).

Select year and variant with environment variables:
    TEHRAN_YEAR=1402 RQ1_VARIANT=v2 python l1_sector_totals.py
    RQ1_VARIANT=v1   reproduces the original (v1) modelling choices, so the effect of every correction can be measured.
    RQ1_SET="calibrate_peak=0,scale_od_to_total_trips=0"   switches single options off/on (attribution runs).
Outputs: outputs/<variant>/<year>/<layer>/ ; the shared L0 grid lives in outputs/L0/.
Every value that changes between years lives here, with its source.
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
IN = ROOT / "inputs"
YEAR = int(os.environ.get("TEHRAN_YEAR", "1403"))
VARIANT = os.environ.get("RQ1_VARIANT", "v2")

# ------------------------------------------------------------------------------------------- model options
OPTIONS = {
    "v1": dict(
        year_specific_transport=False,   # v1: 1403 district trips, mode shares and trip length used for 1402 too
        scale_od_to_total_trips=False,   # v1: OD = resident trips of TR09 only (8.6 M/day)
        statistical_counties=False,      # v1: county gas spread inside the polygons of the 1400 county shapefile
        calibrate_peak=False,            # v1: peak-hour share fixed at 8.5 %
        alpha_energy_basis=False,        # v1: closure ratio = OD litres / gasoline litres (CNG ignored)
        commercial_excl_industrial=False,  # v1: commercial/public gas spread over ALL GHSL non-residential volume
        gasoline_1402_rule="national_119",
        net_generation_1402_rule="heat_rate",
    ),
    "v2": dict(
        year_specific_transport=True,    # each year its own TR09 sheet, mode shares, trip length (1402 = 1401 sheet)
        scale_od_to_total_trips=True,    # OD scaled from resident trips (8.6 M) to all intra-city trips (21.0 M)
        statistical_counties=True,       # gas of "Tehran county" covers all 22 districts (census/statistical county)
        calibrate_peak=True,             # peak demand factor calibrated to the reported district peak speeds (TR03)
        alpha_energy_basis=True,         # closure on energy: OD fuel vs gasoline + CNG (gasoline-equivalent)
        commercial_excl_industrial=True,  # no commercial/public gas on GHSL non-residential volume inside OSM industrial areas
        gasoline_1402_rule="national_115.4",
        net_generation_1402_rule="gross_x_net_ratio",
    ),
}
OPT = dict(OPTIONS[VARIANT])
for kv in filter(None, os.environ.get("RQ1_SET", "").split(",")):
    k, v = kv.split("=")
    OPT[k.strip()] = (v.strip() not in ("0", "false", "False")) if isinstance(OPT.get(k.strip()), bool) else v.strip()
TAG = VARIANT + ("" if not os.environ.get("RQ1_SET") else "_" + os.environ["RQ1_SET"].replace("=", "").replace(",", "_"))

# ------------------------------------------------------------------------------------------- national gasoline
# NIOPDC via MEES (17 Jan 2025): 1403 to date (20 Mar 2024 - 12 Jan 2025) = 124 ML/day vs 115.4 ML/day in the same period
# of 1402 (+7.4 %). EN27 (آمار مصرف بنزین.xlsx, row B39, "1402 from media daily figures") = 42.19 bn L = 115.6 ML/day.
# Radio Farda (Oct 2025): 1401 ~105, 1402 ~115, 1403 ~125 (to 12 Aban). v1 used 119 for 1402 - inconsistent with these.
NATIONAL_1402 = {"national_119": 119.0, "national_115.4": 115.4}[OPT["gasoline_1402_rule"]]
RATIO_1402 = NATIONAL_1402 / 124.0

# ------------------------------------------------------------------------------------------- 1402 net generation
# F079 has no 1402 row. Options: (a) v1: thermal output from heat rate x 1403 net/thermal ratio = 372,935 GWh;
# (b) v2: reported GROSS 1402 (F032 row 'کشور' = 385,975 GWh) x 1403 net/gross (384,701 / 395,568 = 0.97253) = 375,374 GWh.
NET_1402 = {"heat_rate": 372_935.0, "gross_x_net_ratio": 385_975.0 * 384_701.0 / 395_568.0}[OPT["net_generation_1402_rule"]]

Y = {
    1403: dict(
        start="2024-03-20", days=366, esfand_days=30, greg_year=2024,
        # NIOPDC Tehran-region statements 20-22 ML/day (Shana, Mehr, YJC, Entekhab; year of each statement not pinned)
        gasoline_province_ML_day=(21.0, 20.0, 22.3),
        gasoline_core_share=(0.73, 0.71, 0.75),
        national_power=dict(gas_Mm3=73533.0, fo_ML=8983.0, gasoil_ML=12642.0, net_GWh=384701.0),
        national_power_source="F078 row *1403 (incl. non-MoE) ; F079 net 384,701 GWh",
        weather="weather_daily_era5_1403.csv",
        edgar_nc_year="2024", edgar_dir=IN,
        edgar_districts="EDGAR_Districts22_2024_monthly.csv",
        odiac_totals="ODIAC_Tehran_Monthly_Totals_AprDec2024.csv",
        odiac_dir=IN / "odiac",
        satellite="L3/Satellite_DistrictMonth_1403_Overlap.csv",
        air_daily="L3/air_daily_1403_1404.csv",
        trips_sheet=1403,
    ),
    1402: dict(
        start="2023-03-21", days=365, esfand_days=29, greg_year=2023,
        # province 1402 = province 1403 x national ratio (ASSUMPTION: province share of national unchanged).
        # Range: lower = 20.0 x 0.931, upper = 22.3 x 119/124 (keeps v1's 119 as the upper bound).
        gasoline_province_ML_day=((20.2, 19.2, 21.5) if OPT["gasoline_1402_rule"] == "national_119" else
                                  (round(21.0 * RATIO_1402, 2), round(20.0 * RATIO_1402, 2), round(22.3 * 119.0 / 124.0, 2))),
        gasoline_core_share=(0.734, 0.714, 0.754),
        national_power=dict(gas_Mm3=76814.0, fo_ML=6632.0, gasoil_ML=9896.0, net_GWh=round(NET_1402, 0)),
        national_power_source=f"F078 row 1402 (MoE + non-MoE); net generation rule = {OPT['net_generation_1402_rule']}",
        weather="weather_daily_era5_1402.csv",
        edgar_nc_year="2023", edgar_dir=IN / "raw1402",
        edgar_districts="EDGAR_Districts22_2023_monthly.csv",
        odiac_totals="ODIAC_Tehran_Monthly_Totals_AprDec2023.csv",
        odiac_dir=IN / "odiac_2023",
        satellite="L3/Satellite_DistrictMonth_1402.csv",
        air_daily="L3/air_daily_1402.csv",
        trips_sheet=1402,
    ),
}
C = Y[YEAR]
if not OPT["year_specific_transport"]:
    C["trips_sheet"] = 1403

# city-level transport of the year (or of 1403 under v1)
_city = pd.read_csv(IN / "city_transport_by_year.csv").set_index("year_sh")
_ty = YEAR if OPT["year_specific_transport"] else 1403
CITY = _city.loc[_ty].to_dict()

OUTROOT = ROOT / "outputs" / TAG / str(YEAR)
L0DIR = ROOT / "outputs" / "L0"
L0DIR.mkdir(parents=True, exist_ok=True)


def out(layer, year=None, tag=None):
    p = ROOT / "outputs" / (tag or TAG) / str(year or YEAR) / layer
    p.mkdir(parents=True, exist_ok=True)
    return p


def month_days():
    return [31] * 6 + [30] * 5 + [C["esfand_days"]]


def jalali_month_of(dates):
    """Map Gregorian dates to Jalali month 1..12 of YEAR; 0 if outside."""
    start = pd.Timestamp(C["start"])
    doy = (pd.to_datetime(dates) - start).dt.days
    edges = np.concatenate([[0], np.cumsum(month_days())])
    m = np.searchsorted(edges, doy, side="right")
    return np.where((doy < 0) | (doy >= C["days"]), 0, m)

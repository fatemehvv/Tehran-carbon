"""Layer 1 (L1) - sector CO2 totals for Tehran, Jalali year 1403 (or TEHRAN_YEAR), from energy statistics x IPCC factors.

Run:  python l1_sector_totals.py          (reads ./inputs, writes ./outputs/L1)
Needs: pandas, numpy, openpyxl  (xarray + geopandas only for the comparison block, optional)

What this layer produces
  1. Annual CO2 per sector and boundary, central value plus a low-high range (Monte Carlo, 10,000 draws).
  2. A monthly (Jalali) profile for each sector.
  3. A comparison with EDGAR 2025, ODIAC 2025 and the Shahbazi et al. (2022) Tehran inventory.

Boundaries
  CORE   = Tehran + Rey + Shemiranat counties. The 22 municipal districts sit inside these three counties
           (district 1 lies in Shemiranat, district 20 in Rey). L2 later clips CORE to the 22 districts.
  METRO  = CORE + the counties that host the large power plants (Pakdasht = Damavand CC,
           Robat Karim = Rudshur area). Used only for point sources.
Scope 1 = fuel burned inside the boundary. Scope 2 = grid electricity used in Tehran province (reported apart,
never added to Scope 1, to avoid double counting with the power plants).
Every number below carries its source; assumptions are marked ASSUMPTION and get a sensitivity range.
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd

from year_config import IN, YEAR, C, out, month_days
OUT = out("L1")
DAYS = C["days"]  # 1403: 366 (Esfand 30), 1402: 365
RNG = np.random.default_rng(YEAR)
N = 10_000

# ---------------------------------------------------------------- emission factors (IPCC 2006, Vol.2 Ch.1 Tables 1.2 and 1.4)
# Each entry: (central, low, high). Units are given in the name.
P = {
    # natural gas: NCV of Iranian pipeline gas in MJ per m3. ASSUMPTION: 34.5 (range 33.0-37.0), IPCC EF 56.1 kgCO2/GJ
    "ng_ncv_MJ_m3": (34.5, 33.0, 37.0),
    "ng_ef_kg_GJ": (56.1, 54.3, 58.3),
    # gasoline: NCV 44.3 MJ/kg, density 0.74 kg/L (ASSUMPTION range 0.72-0.76), EF 69.3 kg/GJ (67.5-73.0)
    "gas_ncv_MJ_kg": (44.3, 42.5, 44.8),
    "gas_density_kg_L": (0.74, 0.72, 0.76),
    "gas_ef_kg_GJ": (69.3, 67.5, 73.0),
    # diesel (gas oil): NCV 43.0 MJ/kg, density 0.84 kg/L, EF 74.1 kg/GJ (72.6-74.8)
    "dsl_ncv_MJ_kg": (43.0, 41.4, 43.3),
    "dsl_density_kg_L": (0.84, 0.82, 0.86),
    "dsl_ef_kg_GJ": (74.1, 72.6, 74.8),
    # fuel oil (mazut): NCV 40.4 MJ/kg, density 0.96 kg/L, EF 77.4 kg/GJ (75.5-78.8)
    "fo_ncv_MJ_kg": (40.4, 39.8, 41.7),
    "fo_density_kg_L": (0.96, 0.94, 0.99),
    "fo_ef_kg_GJ": (77.4, 75.5, 78.8),

    # --- gasoline 1403 (no official city figure in the received files) -----------------------------
    # Province daily sales: NIOPDC statements in the press 20-22 million L/day (Shana, Mehr), and a cross-check:
    # national 1403 = 124 ML/day (Tehran Times quoting NIOPDC) x Tehran-province share 16.7-18.0 %
    # (share was 19.5 % in 1392 and 18.0 % in 1398 from EN24/EN30 vs EN27) -> 20.7-22.3 ML/day.
    "gasoline_province_ML_day": C["gasoline_province_ML_day"],
    # CORE share of province sales: 5 urban NIOPDC areas + Shahr-e Rey = 0.770 (1392) ... 0.744 (1398), falling
    # ~0.4 pp/yr. ASSUMPTION for 1403: 0.73 (0.71-0.75).
    "gasoline_core_share": C["gasoline_core_share"],

    # --- road diesel ----------------------------------------------------------------------------------
    # Bus fleet fuel 1403 (EN28): 56,612,049 L buses + 1,751,383 L minibuses, fuel type not stated. 3,840 of 5,387
    # buses are diesel (EN29); CNG is metered in m3, so the litres are read as diesel. ASSUMPTION share diesel 0.9-1.0.
    "bus_litres_diesel_share": (1.0, 0.9, 1.0),
    # Trucks, private buses, minibuses outside the municipal fleet: no 1403 activity data. ASSUMPTION: Shahbazi 2022
    # inventory for 2017 (truck 457 + private bus 164 + minibus 249 kt) minus the municipal minibus share,
    # held at the 2017 level with +-40 %.
    "heavy_diesel_other_kt": (790.0, 474.0, 1106.0),

    # --- grid electricity, Scope 2 --------------------------------------------------------------------
    # National thermal plants 1403 (electricity package, F015/EN16): gas 73,533 Mm3, fuel oil 8,983 ML, gas oil
    # 12,642 ML; net national generation 384,701 GWh (all sources). Losses 10.32 % reported (F014) - used only for the
    # delivered-electricity variant.
    "grid_loss_share": (0.1032, 0.0932, 0.1132),
}
NATIONAL_POWER = C["national_power"]


def draw(name):
    c, lo, hi = P[name]
    return RNG.triangular(lo, c, hi, N)


def central(name):
    return P[name][0]


def ef_gas_t_per_Mm3(ncv, ef):            # t CO2 per million m3
    return ncv * ef  # MJ/m3 * kg/GJ = g/m3 ... *1e6 m3 /1e6 g->t  => ncv*ef t per Mm3


def ef_liquid_kg_per_L(ncv, dens, ef):     # kg CO2 per litre
    return ncv * dens * ef / 1000.0


# ---------------------------------------------------------------- inputs
gas = pd.read_csv(IN / "county_gas_annual.csv")
gas = gas[gas.year_sh == YEAR].set_index("county_name")
elec = pd.read_csv(IN / "electricity_province_annual.csv")
elec = elec[(elec.year_sh == YEAR)]
bus = pd.read_csv(IN / "bus_fuel_annual.csv")
bus = bus[bus.year_sh == YEAR].set_index("fleet").value_liters
plants = pd.read_csv(IN / "power_plants_wri_tehran.csv")

CORE = ["تهران", "ری", "شمیرانات"]
POWER_COUNTIES = ["تهران", "ری", "پاکدشت", "رباطکریم"]

# Monte Carlo draws for factors
ng = ef_gas_t_per_Mm3(draw("ng_ncv_MJ_m3"), draw("ng_ef_kg_GJ"))                 # t/Mm3
gsl = ef_liquid_kg_per_L(draw("gas_ncv_MJ_kg"), draw("gas_density_kg_L"), draw("gas_ef_kg_GJ"))
dsl = ef_liquid_kg_per_L(draw("dsl_ncv_MJ_kg"), draw("dsl_density_kg_L"), draw("dsl_ef_kg_GJ"))
fo = ef_liquid_kg_per_L(draw("fo_ncv_MJ_kg"), draw("fo_density_kg_L"), draw("fo_ef_kg_GJ"))
ng_c = ef_gas_t_per_Mm3(central("ng_ncv_MJ_m3"), central("ng_ef_kg_GJ"))
gsl_c = ef_liquid_kg_per_L(central("gas_ncv_MJ_kg"), central("gas_density_kg_L"), central("gas_ef_kg_GJ"))
dsl_c = ef_liquid_kg_per_L(central("dsl_ncv_MJ_kg"), central("dsl_density_kg_L"), central("dsl_ef_kg_GJ"))
fo_c = ef_liquid_kg_per_L(central("fo_ncv_MJ_kg"), central("fo_density_kg_L"), central("fo_ef_kg_GJ"))

rows = []


def add(sector, subsector, boundary, scope, activity, unit, ef_central, ef_unit, samples_t, source, status, note=""):
    s = np.asarray(samples_t, dtype=float)
    if s.ndim == 0:
        s = np.full(N, float(s))
    rows.append(dict(sector=sector, subsector=subsector, boundary=boundary, scope=scope,
                     activity=round(activity, 3), activity_unit=unit, ef_central=round(ef_central, 4), ef_unit=ef_unit,
                     tCO2_central=float(np.median(s)), tCO2_p05=float(np.percentile(s, 5)), tCO2_p95=float(np.percentile(s, 95)),
                     source=source, data_status=status, note=note, _samples=s))


# ---- buildings (natural gas, household + commercial/public), per CORE county
for c in CORE:
    for col, sub in [("household_million_m3", "residential"), ("commercial_public_million_m3", "commercial_public")]:
        a = float(gas.loc[c, col])
        add("buildings", sub, f"county:{c}", "1", a, "million m3 natural gas", ng_c, "t CO2 / million m3", a * ng,
            f"EN18 gas by county {YEAR}", "reported activity")

# ---- industry (natural gas), per CORE county
for c in CORE:
    a = float(gas.loc[c, "industry_million_m3"])
    note = "includes Tehran refinery fuel gas (Rey county); process CO2 of the refinery not covered" if c == "ری" else ""
    add("industry", "industrial_gas", f"county:{c}", "1", a, "million m3 natural gas", ng_c, "t CO2 / million m3", a * ng,
        f"EN18 gas by county {YEAR}", "reported activity", note)

# ---- road transport
prov = draw("gasoline_province_ML_day"); share = draw("gasoline_core_share")
litres = prov * share * 1e6 * DAYS
a_c = central("gasoline_province_ML_day") * central("gasoline_core_share") * 1e6 * DAYS
add("road_transport", "gasoline", "CORE", "1", a_c / 1e6, "million litres gasoline", gsl_c, "kg CO2 / L",
    litres * gsl / 1000.0, "NIOPDC press figures + Tehran Times national 1403 + EN24/EN30 area shares",
    "estimated activity (triangulated)", "no official 1403 city sales in the received files")
for c in CORE:
    a = float(gas.loc[c, "transport_million_m3"])
    add("road_transport", "CNG", f"county:{c}", "1", a, "million m3 natural gas", ng_c, "t CO2 / million m3", a * ng,
        f"EN18 gas by county {YEAR} (transport column)", "reported activity")
bus_l = float(bus.get("bus", 0)) + float(bus.get("minibus", 0))
dshare = draw("bus_litres_diesel_share")
add("road_transport", "diesel_municipal_bus", "city", "1", bus_l / 1e6, "million litres", dsl_c, "kg CO2 / L",
    bus_l * dshare * dsl / 1000.0, f"EN28 bus and minibus fuel {YEAR}", "reported activity, fuel type assumed",
    "litres read as diesel (3,840 of 5,387 buses are diesel; CNG is metered in m3)")
add("road_transport", "diesel_heavy_other", "CORE", "1", np.nan, "-", np.nan, "-", draw("heavy_diesel_other_kt") * 1000.0,
    "Shahbazi et al. 2022 (base year 2017)", "parametric (literature)", "trucks, private buses and minibuses; +-40 %")

# ---- power plants, Scope 1 point sources (gas only; liquid fuel per plant not available)
for c in POWER_COUNTIES:
    a = float(gas.loc[c, "power_plants_million_m3"])
    b = "CORE" if c in CORE else "METRO"
    pl = {"تهران": "Besat, Tarasht", "ری": "Rey", "پاکدشت": "Damavand CC (2,800 MW)", "رباطکریم": "Rudshur area"}[c]
    add("power_plants", f"gas:{c}", f"{b}:county:{c}", "1", a, "million m3 natural gas", ng_c, "t CO2 / million m3", a * ng,
        f"EN18 gas by county {YEAR} (power column)", "reported activity", f"plants: {pl}; fuel oil/gas oil at plant level unknown")

# ---- v2: liquid fuels sold by NIOPDC in the CORE areas (diesel, fuel oil, kerosene, LPG) - "Scope 1 extended"
# Not in the base total because (i) the latest area sales are for 1398, (ii) the central area ("ناحيه مركز") books bulk
# diesel sales whose place of combustion is unknown. Reported as a separate line so the base stays comparable to v1.
# Diesel: CORE areas (5 urban areas + Shahr-e Rey) 1395-1398 mean (EN24/EN30), scaled by national gas-oil use
#   1400/1396-1398 mean (ترازنامه انرژی: 38,140 vs 33,296 ML -> 1.145), minus the road diesel already counted above.
#   ASSUMPTION range 0.6-1.2 x central (unknown place of combustion of bulk sales; 1402/1403 growth unknown).
# Fuel oil, kerosene: same CORE areas, 1395-1398 mean, no scaling (small).
# LPG: province 1396 (seasonal index file: 232.5 kt) x CORE share of province gasoline (0.73), x national LPG trend
#   1400/1396 (3,362/3,802 = 0.884). EF LPG 63.1 kg/GJ x 47.3 MJ/kg = 2.985 t/t (IPCC 2006).
if "liquid_fuels" not in P:
    P["liquid_fuels_scale"] = (1.0, 0.6, 1.2)
fsa = pd.read_csv(IN / "fuel_sales_annual_historical.csv")
_core_areas = ["ناحيه مركز", "ناحيه شمال", "ناحيه جنوب", "ناحيه شرق", "ناحيه غرب", "شهر ري"]
_fs = fsa[fsa.distribution_area.isin(_core_areas) & fsa.year_sh.between(1395, 1398)]
_m = _fs.groupby(["carrier", "year_sh"]).value_thousand_liters.sum().groupby(level=0).mean() / 1e3   # ML/yr
dsl_hist = float(_m["diesel"]); fo_hist = float(_m["fuel_oil"]); ker_hist = float(_m["kerosene"])
dsl_scaled = dsl_hist * 38140.0 / ((30271.6 + 32934.9 + 36682.4) / 3)
dsl_road_counted = (bus_l / 1e6) + central("heavy_diesel_other_kt") * 1e3 / dsl_c / 1e3  # ML already in road lines
dsl_extra = max(dsl_scaled - dsl_road_counted, 0.0)
lscale = draw("liquid_fuels_scale")
add("liquid_fuels_niopdc", "diesel_non_road_and_unattributed", "CORE", "1x", dsl_extra, "million litres (est.)", dsl_c, "kg CO2 / L",
    dsl_extra * 1e6 * dsl * lscale / 1000.0, "EN24/EN30 CORE-area sales 1395-1398 x national gas-oil trend; minus road diesel counted",
    "estimated (historical sales)", f"CORE diesel sales mean {dsl_hist:.0f} ML/yr (1395-98)")
add("liquid_fuels_niopdc", "fuel_oil", "CORE", "1x", fo_hist, "million litres (hist.)", fo_c, "kg CO2 / L",
    fo_hist * 1e6 * fo * lscale / 1000.0, "EN24/EN30 CORE-area sales 1395-1398 mean", "estimated (historical sales)")
ker_ef = 0.80 * 43.8 * 71.9 / 1000.0                 # kerosene: 0.80 kg/L x 43.8 MJ/kg x 71.9 kg/GJ (IPCC)
add("liquid_fuels_niopdc", "kerosene", "CORE", "1x", ker_hist, "million litres (hist.)", ker_ef, "kg CO2 / L",
    ker_hist * 1e6 * ker_ef * lscale / 1000.0, "EN24/EN30 CORE-area sales 1395-1398 mean", "estimated (historical sales)")
lpg_kt = 232.5 * 0.73 * (3362.4 / 3801.8)
add("liquid_fuels_niopdc", "LPG", "CORE", "1x", lpg_kt, "kt LPG (est.)", 2.985, "t CO2 / t",
    lpg_kt * 1e3 * 2.985 * lscale, "Seasonal index Tehran province 1396 x CORE share x national LPG trend", "estimated (historical)")

# ---- Scope 2: grid electricity used in Tehran province
gen_t = (NATIONAL_POWER["gas_Mm3"] * ng + NATIONAL_POWER["fo_ML"] * 1e6 * fo / 1000 + NATIONAL_POWER["gasoil_ML"] * 1e6 * dsl / 1000)
grid_ef = gen_t / (NATIONAL_POWER["net_GWh"] * 1000)  # t/MWh, generation-based (national average incl. non-thermal)
grid_ef_c = (NATIONAL_POWER["gas_Mm3"] * ng_c + NATIONAL_POWER["fo_ML"] * 1e6 * fo_c / 1000 + NATIONAL_POWER["gasoil_ML"] * 1e6 * dsl_c / 1000) / (NATIONAL_POWER["net_GWh"] * 1000)
elec_by = elec.set_index("sector").value_GWh
for sec, sub in [("household", "residential"), ("public", "public"), ("industry", "industrial"), ("agriculture", "agriculture")]:
    if sec in elec_by:
        a = float(elec_by[sec])
        add("scope2_electricity", sub, "province", "2", a, "GWh", grid_ef_c, "t CO2 / MWh (generation-based)",
            a * 1000 * grid_ef, f"EN04/F014 electricity {YEAR}; grid factor rebuilt from national plant fuel", "reported activity")
other = float(elec_by["other_and_streetlighting"])
add("scope2_electricity", "lighting_and_other", "province", "2", other, "GWh", grid_ef_c, "t CO2 / MWh (generation-based)",
    other * 1000 * grid_ef, "EN04/F014 two columns with unresolved labels, summed", "reported activity")

res = pd.DataFrame(rows)
samples = np.vstack(res["_samples"].values)
res = res.drop(columns="_samples")

# ---------------------------------------------------------------- summaries
def summarise(mask, label):
    s = samples[mask.values].sum(axis=0)
    return dict(group=label, tCO2_central=float(np.median(s)), tCO2_p05=float(np.percentile(s, 5)), tCO2_p95=float(np.percentile(s, 95)))

scope1 = res.scope == "1"
summary = [
    summarise(scope1 & (res.sector == "buildings"), "Buildings (CORE)"),
    summarise(scope1 & (res.sector == "road_transport"), "Road transport (CORE)"),
    summarise(scope1 & (res.sector == "industry"), "Industry gas incl. refinery fuel (CORE)"),
    summarise(scope1 & (res.sector == "power_plants") & res.boundary.str.startswith("CORE"), "Power plants inside CORE"),
    summarise(scope1 & (res.sector == "power_plants") & res.boundary.str.startswith("METRO"), "Power plants METRO ring"),
    summarise(scope1 & (res.boundary.str.startswith("METRO") == False), "Scope 1 total CORE"),
    summarise(scope1, "Scope 1 total METRO (CORE + ring plants)"),
    summarise(res.scope == "2", "Scope 2 grid electricity (province, reported apart)"),
    summarise(res.scope == "1x", "Liquid fuels NIOPDC CORE (estimated, outside base)"),
    summarise(((res.scope == "1") & (res.boundary.str.startswith("METRO") == False)) | (res.scope == "1x"),
              "Scope 1 extended CORE (base + liquid fuels)"),
]
summary = pd.DataFrame(summary)
for d in (res, summary):
    for c in ["tCO2_central", "tCO2_p05", "tCO2_p95"]:
        d[c.replace("tCO2", "MtCO2")] = (d[c] / 1e6).round(3)

# ---------------------------------------------------------------- monthly profiles (Jalali months)
MONTHS = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور", "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"]
mdays = np.array(month_days())

# gasoline: mean monthly share 1395-1398 over the CORE areas (EN23/EN31); per-day rate kept from history
fm = pd.read_csv(IN / "fuel_sales_monthly_historical.csv")
core_areas = ["ناحيه مركز", "ناحيه شمال", "ناحيه جنوب", "ناحيه شرق", "ناحيه غرب", "شهر ري"]
fm = fm[(fm.carrier == "gasoline") & fm.distribution_area.isin(core_areas)]
order = {n: i for i, n in enumerate(["فروردين", "ارديبهشت", "خرداد", "تير", "مرداد", "شهريور", "مهر", "آبان", "آذر", "دي", "بهمن", "اسفند"])}
fm["m"] = fm.month_name.map(order)
yr = fm.groupby(["year_sh", "m"]).value_thousand_liters.sum().unstack()
gas_share = (yr.div(yr.sum(axis=1), axis=0)).mean().values
gas_share = gas_share / gas_share.sum()

# heating: heating degree-days (base 18 C) from the five Open-Meteo points, mapped to Jalali months
WEATHER_FALLBACK = False
if (IN / C["weather"]).exists():
    w = pd.read_csv(IN / C["weather"])
    w = w.groupby("date_local").temperature_mean_C.mean().reset_index()
    w["date"] = pd.to_datetime(w.date_local)
    start = pd.Timestamp(C["start"])
else:  # ASSUMPTION (temporary): weather of the year not yet received -> reuse 1403 daily temperatures by day-of-year
    WEATHER_FALLBACK = True
    w = pd.read_csv(IN / "weather_daily_preserved_1403.csv")
    w = w.groupby("date_local").temperature_mean_C.mean().reset_index()
    w["date"] = pd.to_datetime(w.date_local)
    start = pd.Timestamp("2024-03-20")
w["doy"] = (w.date - start).dt.days
edges = np.concatenate([[0], np.cumsum(mdays)])
w["m"] = np.searchsorted(edges, w.doy, side="right") - 1
w = w[(w.m >= 0) & (w.m < 12)]
w["hdd"] = (18.0 - w.temperature_mean_C).clip(lower=0)
hdd = w.groupby("m").hdd.sum().reindex(range(12), fill_value=0).values
# ASSUMPTION: 25 % of residential gas is weather-independent (cooking, hot water), spread by days; 75 % follows HDD.
BASE = 0.25
res_prof = BASE * mdays / mdays.sum() + (1 - BASE) * hdd / hdd.sum()
com_prof = 0.40 * mdays / mdays.sum() + 0.60 * hdd / hdd.sum()   # ASSUMPTION: commercial less heating-driven
flat = mdays / mdays.sum()

prof = pd.DataFrame({"month": range(1, 13), "month_name": MONTHS, "days": mdays, "HDD18": hdd.round(1),
                     "gasoline_share": gas_share.round(4), "residential_gas_share": res_prof.round(4),
                     "commercial_gas_share": com_prof.round(4), "flat_share": flat.round(4)})

def central_of(mask):
    return float(np.median(samples[mask.values].sum(axis=0)))

monthly = []
groups = {
    "buildings_residential": (scope1 & (res.subsector == "residential"), res_prof),
    "buildings_commercial": (scope1 & (res.subsector == "commercial_public"), com_prof),
    "road_gasoline": (scope1 & (res.subsector == "gasoline"), gas_share),
    "road_CNG_diesel": (scope1 & (res.sector == "road_transport") & (res.subsector != "gasoline"), flat),
    "industry": (scope1 & (res.sector == "industry"), flat),
    "power_plants_CORE": (scope1 & (res.sector == "power_plants") & res.boundary.str.startswith("CORE"), flat),
}
for g, (mask, shares) in groups.items():
    tot = central_of(mask)
    for i in range(12):
        monthly.append(dict(group=g, month=i + 1, month_name=MONTHS[i], tCO2=tot * shares[i]))
monthly = pd.DataFrame(monthly)
mpiv = monthly.pivot_table(index=["month", "month_name"], columns="group", values="tCO2").reset_index()
mpiv["total_CORE"] = mpiv[[c for c in groups]].sum(axis=1)

# ---------------------------------------------------------------- comparison with other inventories
cmp_rows = []
core_tot = summary.set_index("group").loc["Scope 1 total CORE", "tCO2_central"]
sb = dict(road_transport=13.384, buildings=18.339, power_plants=6.919, refinery=2.296, industry=5.781, total=47.071)
ours = {k: summary.set_index("group").loc[v, "tCO2_central"] / 1e6 for k, v in
        [("road_transport", "Road transport (CORE)"), ("buildings", "Buildings (CORE)"),
         ("industry", "Industry gas incl. refinery fuel (CORE)"), ("power_plants", "Power plants inside CORE")]}
try:
    ed = pd.read_csv(IN / C["edgar_districts"]).groupby("sector").tCO2.sum() / 1e6
    edgar = dict(road_transport=ed.get("TRANSPORT"), buildings=ed.get("BUILDINGS"), industry=ed.get("IND_COMBUSTION"),
                 power_plants=ed.get("POWER_INDUSTRY"))
except FileNotFoundError:
    edgar = {}
for k in ["road_transport", "buildings", "industry", "power_plants"]:
    cmp_rows.append(dict(sector=k, this_study_CORE_Mt=round(ours[k], 2),
                         EDGAR2025_22districts_Mt=None if edgar.get(k) is None else round(edgar[k], 2),
                         Shahbazi2022_2017_city_Mt=sb[k] + (sb["refinery"] if k == "industry" else 0)))
cmp = pd.DataFrame(cmp_rows)
cmp.loc[len(cmp)] = dict(sector="total_scope1", this_study_CORE_Mt=round(core_tot / 1e6, 2),
                         EDGAR2025_22districts_Mt=round(sum(v for v in edgar.values() if v is not None), 2) if edgar else None,
                         Shahbazi2022_2017_city_Mt=sb["total"])
try:
    od = pd.read_csv(IN / C["odiac_totals"])
    od = od[od.month_gregorian.str[:4].astype(int) == C["greg_year"]]
    od = od[od.month_gregorian.str[-2:].astype(int) >= 4]
    _days = sum(pd.Period(m).days_in_month for m in od.month_gregorian)
    odiac_annualised = od.odiac_tCO2.sum() / _days * DAYS / 1e6
except FileNotFoundError:
    od = pd.DataFrame(dict(month_gregorian=pd.Series([], dtype=str), odiac_tCO2=pd.Series([], dtype=float))); odiac_annualised = float("nan")

# monthly pattern check: our CORE total vs EDGAR vs ODIAC (Gregorian months approximated by Jalali months shifted:
# Farvardin ~ Apr, ... Dey ~ Jan). Only shape (share of the Apr-Dec sum) is compared.
greg_for_jalali = [4, 5, 6, 7, 8, 9, 10, 11, 12, 1, 2, 3]
ours_m = pd.Series(mpiv.total_CORE.values, index=greg_for_jalali)
try:
    ed_m = pd.read_csv(IN / C["edgar_districts"]).groupby("month").tCO2.sum()
except FileNotFoundError:
    ed_m = None
od["m"] = od.month_gregorian.str[-2:].astype(int)
od_m = od.set_index("m").odiac_tCO2
shape = pd.DataFrame({"this_study": ours_m, "EDGAR": ed_m, "ODIAC": od_m}).loc[[4, 5, 6, 7, 8, 9, 10, 11, 12]]
shape = shape / shape.sum()
shape_corr = shape.corr().round(2)

# ---------------------------------------------------------------- write
res.to_csv(OUT / f"L1_sector_lines_{YEAR}.csv", index=False, encoding="utf-8-sig")
summary.to_csv(OUT / f"L1_summary_{YEAR}.csv", index=False, encoding="utf-8-sig")
mpiv.to_csv(OUT / f"L1_monthly_{YEAR}.csv", index=False, encoding="utf-8-sig")
prof.to_csv(OUT / f"L1_monthly_profiles_{YEAR}.csv", index=False, encoding="utf-8-sig")
cmp.to_csv(OUT / "L1_comparison.csv", index=False, encoding="utf-8-sig")
shape.round(4).to_csv(OUT / "L1_monthly_shape_AprDec.csv", encoding="utf-8-sig")
meta = dict(year=YEAR, monte_carlo_draws=N, grid_ef_t_per_MWh_central=round(grid_ef_c, 3),
            grid_ef_delivered_t_per_MWh=round(grid_ef_c / (1 - central("grid_loss_share")), 3),
            ng_ef_t_per_Mm3=round(ng_c, 1), gasoline_kg_per_L=round(gsl_c, 3), diesel_kg_per_L=round(dsl_c, 3),
            odiac_22districts_annualised_Mt=round(odiac_annualised, 2),
            monthly_shape_correlation=shape_corr.to_dict(), parameters=P,
            weather_fallback_1403=WEATHER_FALLBACK, national_power=NATIONAL_POWER,
            national_power_source=C["national_power_source"])
(OUT / "L1_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

with pd.ExcelWriter(OUT / f"L1_Tehran_CO2_{YEAR}.xlsx") as xw:
    summary[["group", "MtCO2_central", "MtCO2_p05", "MtCO2_p95"]].to_excel(xw, sheet_name="Summary", index=False)
    cmp.to_excel(xw, sheet_name="Comparison", index=False)
    res.drop(columns=["tCO2_central", "tCO2_p05", "tCO2_p95"]).to_excel(xw, sheet_name="Lines", index=False)
    mpiv.round(0).to_excel(xw, sheet_name="Monthly_tCO2", index=False)
    prof.to_excel(xw, sheet_name="Monthly_profiles", index=False)
    shape.round(4).reset_index(names="greg_month").to_excel(xw, sheet_name="Shape_vs_EDGAR_ODIAC", index=False)
    pd.DataFrame([(k, *v) for k, v in P.items()], columns=["parameter", "central", "low", "high"]).to_excel(xw, sheet_name="Parameters", index=False)

print(summary[["group", "MtCO2_central", "MtCO2_p05", "MtCO2_p95"]].to_string(index=False))
print("\nComparison (Mt):\n", cmp.to_string(index=False))
print("\nODIAC 22 districts annualised Mt:", round(odiac_annualised, 2))
print("Grid EF t/MWh (generation / delivered):", meta["grid_ef_t_per_MWh_central"], meta["grid_ef_delivered_t_per_MWh"])
print("\nMonthly shape Apr-Dec (share):\n", shape.round(3).to_string())
print("\nShape correlation:\n", shape_corr.to_string())
print("\nWritten to", OUT)

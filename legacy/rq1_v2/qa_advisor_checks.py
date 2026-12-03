"""QA for the advisor's comments (run after L1 and L2 for both years):  python qa_advisor_checks.py

QA1  CO2-only, boundary-harmonised comparison with Shahbazi et al. (2022, Atmos. Res. 275:106240, Table 3, year 2017).
     Shahbazi's sector totals are ALREADY CO2-only (Table 3 has one column per pollutant; CO2e appears only in Fig. 11).
     What differs is the boundary, so we remove from Shahbazi what our CORE scope 1 does not contain:
       - Montazer-Qaem power plant (Fardis/Karaj, outside CORE): ~1.9 x the other three Tehran plants together
         (Shahbazi Sect. 3) -> 6919 x 1.9/2.9 = 4533 kt removed.
       - Cement PROCESS CO2 (calcination; our inventory is energy-only). ASSUMPTION: process = 60 % (50-65 %) of the
         plant's 3825 kt (IPCC: ~0.52 t CO2/t clinker from calcination vs ~0.30-0.35 from fuel).
       - Terminals and airport LTO (352 kt): not in our scope.
     The refinery (2296 kt) is moved into industry, because our industry gas of Rey county includes the refinery's fuel gas.
QA2  Independent energy cross-check of transport vs buildings: fuel in PJ x carbon content, both years, plus the monthly
     split (transport > buildings in summer, buildings >> transport in winter).
QA3  Speed-fuel curve: old (ad-hoc) vs new (Barth & Boriboonsomsin 2008) and its effect on the L2 road map.
Outputs: outputs/QA/*.csv, *.png
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from speed_fuel import fuel_rel

from year_config import TAG
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / TAG / "QA"; OUT.mkdir(parents=True, exist_ok=True)
YDIR = {1403: ROOT / "outputs" / TAG / "1403", 1402: ROOT / "outputs" / TAG / "1402"}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})

# ------------------------------------------------------------------ QA1
SH = dict(road=13.384, buildings=18.339, industries=5.781, cement=3.825, refinery=2.296, power=6.919, terminals=0.352)
MQ = SH["power"] * 1.9 / 2.9
proc = {k: SH["cement"] * f for k, f in dict(central=0.60, low=0.50, high=0.65).items()}
L1 = {y: pd.read_csv(YDIR[y] / "L1" / f"L1_sector_lines_{y}.csv") for y in YDIR}


def ours(y):
    L = L1[y]; core = ~L.boundary.str.startswith("METRO") & (L.scope.astype(str) == "1")
    s = lambda m: float(L.loc[core & m, "MtCO2_central"].sum())
    return dict(road=s(L.sector == "road_transport"), buildings=s(L.sector == "buildings"),
                industry=s(L.sector == "industry"), power=s(L.sector == "power_plants"))


q1 = []
for sec, raw, harm, note in [
    ("Road transport", SH["road"], SH["road"], "same scope (all on-road vehicle types)"),
    ("Buildings (residential+commercial+public)", SH["buildings"], SH["buildings"], "same scope"),
    ("Industry incl. refinery fuel", SH["industries"] + SH["refinery"], SH["industries"] - proc["central"] + SH["refinery"],
     "Shahbazi industries - cement process CO2 (60 %) + refinery"),
    ("Power plants", SH["power"], SH["power"] - MQ, "Montazer-Qaem removed (outside CORE)"),
    ("Terminals + airport", SH["terminals"], 0.0, "not in our scope"),
]:
    key = {"Road transport": "road", "Buildings (residential+commercial+public)": "buildings",
           "Industry incl. refinery fuel": "industry", "Power plants": "power"}.get(sec)
    q1.append(dict(sector=sec, Shahbazi2017_as_published_Mt=round(raw, 2), Shahbazi2017_harmonised_Mt=round(harm, 2),
                   this_study_1402_Mt=round(ours(1402)[key], 2) if key else 0.0,
                   this_study_1403_Mt=round(ours(1403)[key], 2) if key else 0.0, harmonisation=note))
q1 = pd.DataFrame(q1)
tot = q1.drop(columns=["sector", "harmonisation"]).sum().round(2)
q1.loc[len(q1)] = dict(sector="TOTAL scope 1 (CO2 only)", **tot.to_dict(), harmonisation="")
lo = q1.iloc[:5].Shahbazi2017_harmonised_Mt.sum() + proc["central"] - proc["high"]
hi = q1.iloc[:5].Shahbazi2017_harmonised_Mt.sum() + proc["central"] - proc["low"]
q1.to_csv(OUT / "QA1_Shahbazi_CO2_harmonised.csv", index=False)
print("QA1 CO2-only, harmonised boundary (Mt):\n", q1.drop(columns="harmonisation").to_string(index=False))
print(f"   Shahbazi harmonised total range for cement process 50-65 %: {lo:.2f}-{hi:.2f} Mt")

fig, ax = plt.subplots(figsize=(8.5, 4.2))
lab = ["Road", "Buildings", "Industry\n(+refinery fuel)", "Power plants\n(in CORE)"]
x = np.arange(4); w = 0.2
for i, (c, n, col) in enumerate([("Shahbazi2017_as_published_Mt", "Shahbazi 2017, as published (CO2)", "#c9c9c9"),
                                  ("Shahbazi2017_harmonised_Mt", "Shahbazi 2017, harmonised boundary", "#7a7a7a"),
                                  ("this_study_1402_Mt", "This study 1402", "#6aa6d8"),
                                  ("this_study_1403_Mt", "This study 1403", "#1f5f99")]):
    ax.bar(x + (i - 1.5) * w, q1[c].iloc[:4], w, label=n, color=col)
ax.set_xticks(x, lab); ax.set_ylabel("Mt CO2 / year (CO2 only)")
ax.set_title("Scope-1 CO2 by sector: this study vs Shahbazi et al. (2022), same gas, same boundary")
ax.legend(frameon=False, fontsize=8.5); fig.tight_layout(); fig.savefig(OUT / "QA1_Shahbazi_CO2_harmonised.png", dpi=200)

# ------------------------------------------------------------------ QA2
NCV = dict(gasoline_MJ_kg=44.3, gasoline_kg_L=0.74, gas_MJ_m3=34.5, diesel_MJ_kg=43.0, diesel_kg_L=0.84)
q2 = []
for y in YDIR:
    L = L1[y]; core = ~L.boundary.str.startswith("METRO") & (L.scope.astype(str) == "1")
    a = lambda m: float(L.loc[core & m, "activity"].sum())
    t = lambda m: float(L.loc[core & m, "MtCO2_central"].sum())
    gas_b = a(L.sector == "buildings"); gasol = a(L.subsector == "gasoline"); cng = a(L.subsector == "CNG")
    bus = a(L.subsector == "diesel_municipal_bus")
    PJ_b = gas_b * NCV["gas_MJ_m3"] / 1e3
    PJ_t = (gasol * NCV["gasoline_kg_L"] * NCV["gasoline_MJ_kg"] + cng * NCV["gas_MJ_m3"]
            + bus * NCV["diesel_kg_L"] * NCV["diesel_MJ_kg"]) / 1e3
    heavy = float(L.loc[core & (L.subsector == "diesel_heavy_other"), "MtCO2_central"].sum())
    PJ_t += heavy * 1e6 / 74.1 / 1e3      # heavy diesel back-converted at 74.1 t/TJ
    for sec, pj, mt in [("buildings (natural gas)", PJ_b, t(L.sector == "buildings")),
                        ("road transport (gasoline+CNG+diesel)", PJ_t, t(L.sector == "road_transport"))]:
        q2.append(dict(year=y, sector=sec, final_energy_PJ=round(pj, 1), MtCO2=round(mt, 2), tCO2_per_TJ=round(mt * 1e6 / (pj * 1e3), 1)))
q2 = pd.DataFrame(q2)
q2["buildings_to_road_ratio"] = q2.groupby("year").MtCO2.transform(lambda s: round(s.iloc[0] / s.iloc[1], 2))
q2.to_csv(OUT / "QA2_energy_crosscheck.csv", index=False)
print("\nQA2 energy cross-check (CORE):\n", q2.to_string(index=False))

mon = pd.read_csv(YDIR[1403] / "L1" / "L1_monthly_1403.csv")
mon["road"] = (mon.road_gasoline + mon.road_CNG_diesel) / 1e6
mon["buildings"] = (mon.buildings_residential + mon.buildings_commercial) / 1e6
mon[["month", "road", "buildings"]].round(3).to_csv(OUT / "QA2_monthly_road_vs_buildings_1403.csv", index=False)
fig, ax = plt.subplots(figsize=(8.5, 3.8))
mnames = ["Far", "Ord", "Kho", "Tir", "Mor", "Sha", "Meh", "Aba", "Aza", "Dey", "Bah", "Esf"]
ax.plot(mnames, mon.road, "o-", color="#d9822b", label="Road transport")
ax.plot(mnames, mon.buildings, "s-", color="#1f5f99", label="Buildings (gas heating, hot water, cooking)")
ax.fill_between(range(12), mon.road, mon.buildings, where=mon.road > mon.buildings, color="#d9822b", alpha=0.15)
ax.set_ylabel("Mt CO2 / month"); ax.set_title("Tehran CORE 1403: transport leads in the warm half, buildings dominate in winter")
ax.legend(frameon=False); fig.tight_layout(); fig.savefig(OUT / "QA2_monthly_road_vs_buildings_1403.png", dpi=200)
n_road_lead = int((mon.road > mon.buildings).sum())
print(f"   months with road > buildings (1403): {n_road_lead} of 12")

# ------------------------------------------------------------------ QA3
old = lambda v: 0.6 + 12.0 / np.clip(v, 5, 130) + 0.00006 * np.clip(v, 5, 130) ** 2
v = np.arange(8, 131, 1.0)
pd.DataFrame(dict(speed_kmh=v, rel_old=old(v) / old(50.0), rel_new_BB2008=fuel_rel(v))).round(3).to_csv(
    OUT / "QA3_speed_curve.csv", index=False)
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.plot(v, old(v) / old(50.0), "--", color="#999", label="previous (ad-hoc COPERT-shaped)")
ax.plot(v, fuel_rel(v), color="#1f5f99", lw=2, label="Barth & Boriboonsomsin (2008), real-world")
ax.axvline(19.3, color="#d9822b", ls=":", lw=1); ax.text(20.5, 2.6, "modelled Tehran\npeak speed 19 km/h", color="#d9822b", fontsize=8)
ax.set_xlabel("average link speed (km/h)"); ax.set_ylabel("CO2 per km relative to 50 km/h")
ax.set_ylim(0.8, 3.4); ax.legend(frameon=False); ax.set_title("Lower speed = more CO2 per km (below ~70 km/h)")
fig.tight_layout(); fig.savefig(OUT / "QA3_speed_curve.png", dpi=200)
for y in YDIR:
    s = json.load(open(YDIR[y] / "L2" / "L2_summary.json"))
    print(f"QA3 {y}: road CO2 inside the 22 districts {s['by_sector_inside_22_districts_Mt']['road_transport']} Mt; "
          f"peak speed {s['modelled_peak_speed_kmh']} km/h")
print("written to", OUT)

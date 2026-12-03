"""Build the year-specific transport inputs of v2 straight from the raw municipal Excel files (inputs/raw_excel/).

Why: v1 used the 1403 district trips, mode shares and trip length for BOTH years. The workbooks contain separate
1402 columns/sheets, so each year now gets its own values. Every value keeps its source file, sheet and cell.

Outputs
  inputs/district_trips_by_year.csv   district x year: production, attraction (resident daily trips, TR09)
  inputs/city_transport_by_year.csv   year: total daily intra-city trips, mean trip length, mode shares, network speed

Important caveats written into the tables (column note):
  - TR09 sheet "1402" is IDENTICAL to sheet "1401" (every cell). The municipality republished the 1401 estimate.
  - Mode shares 1402 = 1401 (identical); network speed 1402 = 1401 (identical). Trip length 1402 (9.48) differs.
  - The district table counts RESIDENT trips only: 8.60 M/day in 1403, versus 21.0 M/day for ALL intra-city trips
    (city table). v1 treated 8.6 M as the full demand.
Run: python build_inputs_v2.py
"""
from pathlib import Path
import re
import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "inputs" / "raw_excel"
FA = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def num(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).translate(FA).replace("/", ".").replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


# ---------------------------------------------------------------- district trips (TR09)
wb = openpyxl.load_workbook(RAW / "تعداد سفر روزانه بر حسب مناطق تهران.xlsx", data_only=True)
rows = []
for sheet in ["1397", "1398", "1401", "1402", "1403"]:
    ws = wb[sheet]
    for r in ws.iter_rows(min_row=1, max_row=ws.max_row):
        name = r[0].value
        m = re.match(r"\s*منطقه\s*(\d+)", str(name or ""))
        if not m:
            continue
        d = int(m.group(1))
        rows.append(dict(district_id=f"TEH_D{d:02d}", district=d, year_sh=int(sheet),
                         production_resident_trips=num(r[1].value), attraction_resident_trips=num(r[2].value),
                         source=f"TR09 'تعداد سفر روزانه بر حسب مناطق تهران.xlsx' sheet {sheet} row {r[0].row}"))
dtrips = pd.DataFrame(rows)
p01 = dtrips[dtrips.year_sh == 1401].set_index("district_id")[["production_resident_trips", "attraction_resident_trips"]]
p02 = dtrips[dtrips.year_sh == 1402].set_index("district_id")[["production_resident_trips", "attraction_resident_trips"]]
identical = bool((p01 == p02).all().all())
dtrips["note"] = ""
if identical:
    dtrips.loc[dtrips.year_sh.isin([1401, 1402]), "note"] = "sheet 1402 identical to sheet 1401 (republished estimate)"
dtrips.to_csv(ROOT / "inputs" / "district_trips_by_year.csv", index=False, encoding="utf-8-sig")
print("district trips: years", sorted(dtrips.year_sh.unique()), "| 1402 identical to 1401:", identical)
print(dtrips.groupby("year_sh")[["production_resident_trips", "attraction_resident_trips"]].sum().round(0))


# ---------------------------------------------------------------- city-level series
def series(fname, value_col=1):
    ws = openpyxl.load_workbook(RAW / fname, data_only=True).worksheets[-1]
    out = {}
    for r in ws.iter_rows(min_row=1, max_row=ws.max_row):
        y = num(r[0].value)
        if y and 1380 < y < 1410:
            out[int(y)] = (num(r[value_col].value), f"{fname} {ws.title}!{r[value_col].coordinate}")
    return out


trips = series("آمار تعداد سفر روزانه در شهر تهران.xlsx")
tlen = series("آمار طول سفر درون شهر تهران.xlsx")
speed = series("آمار متوسط سرعت در شبکه معابر شهر تهران.xlsx")
ws = openpyxl.load_workbook(RAW / "آمار سهم انواع وسایل نقلیه از سفرهای درون شهری.xlsx", data_only=True).worksheets[-1]
hdr = {int(num(c.value)): c.column - 1 for c in ws[2] if num(c.value)}
keys = {"تاکسی": "share_taxi_app", "شخصی": "share_private_car", "اتوبوس": "share_bus", "مترو": "share_metro", "موتور": "share_motorcycle"}
shares = {y: {} for y in hdr}
for r in ws.iter_rows(min_row=3, max_row=ws.max_row):
    lab = str(r[0].value or "")
    k = next((v for kk, v in keys.items() if kk in lab), None)
    if k:
        for y, ci in hdr.items():
            shares[y][k] = (num(r[ci].value) / 100.0, f"mode-share workbook {ws.title}!{r[ci].coordinate}")
city = []
for y in [1401, 1402, 1403]:
    rec = dict(year_sh=y,
               total_intracity_person_trips_M=trips[y][0], src_trips=trips[y][1],
               mean_trip_length_km=tlen[y][0], src_trip_length=tlen[y][1],
               network_speed_kmh=speed[y][0], src_speed=speed[y][1])
    for k, (v, s) in shares[y].items():
        rec[k] = v; rec["src_" + k] = s
    city.append(rec)
city = pd.DataFrame(city)
notes = []
for col in ["share_private_car", "share_taxi_app", "share_motorcycle", "network_speed_kmh"]:
    if city.loc[city.year_sh == 1401, col].item() == city.loc[city.year_sh == 1402, col].item():
        notes.append(f"{col}: 1402 identical to 1401")
city["note"] = "; ".join(notes)
city.to_csv(ROOT / "inputs" / "city_transport_by_year.csv", index=False, encoding="utf-8-sig")
print(city.drop(columns=[c for c in city.columns if c.startswith("src_")]).to_string(index=False))

# ---------------------------------------------------------------- national gasoline (EN27) - for the 1402 ratio
ws = openpyxl.load_workbook(RAW / "آمار مصرف بنزین.xlsx", data_only=True).worksheets[-1]
g = [(r[0].value, num(r[1].value), r[1].coordinate) for r in ws.iter_rows(min_row=4) if num(r[0].value)]
print("\nEN27 national gasoline (thousand L/yr), last rows:")
for y, v, c in g[-4:]:
    print(f"  label {y}: {v:,.0f} -> {v / 1e3 / 365:.1f} ML/day  ({c})")
print("  NOTE: two rows are labelled 1402; the first (38.2 bn L = 104.8 ML/day) matches 1401 (~105 ML/day, Radio Farda;"
      " the sheet has no 1401 row), the second (42.19 bn L = 115.6 ML/day) is flagged '1402 from media daily figures'.")

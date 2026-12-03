"""ERA5-Land daily (GEE export Tehran_ERA5_daily_1402_1403.csv: date, t2m_mean_C, t2m_min_C, t2m_max_C, wind10_ms)
-> weather tables in the format the layers read (date_local, temperature_mean_C, wind_speed_mean_kmh), for both years.

Bias correction (delta method). The GEE export averages the whole study box, which includes the Alborz slopes, so it is
colder than the city. Against the city-point series of 1403 (Open-Meteo, 35.61N 51.36E, 1111 m) the daily mean differs by
a nearly constant offset (r = 0.99). We add that mean offset to every ERA5 temperature in BOTH years.
ASSUMPTION: the offset (an elevation effect, ~6.5 K/km) is the same in 1402 and 1403.
Wind is the speed of the daily-mean wind vector (lower than the mean scalar speed); used only for shapes.
Run: python prep_weather_era5.py
"""
import pandas as pd
from year_config import IN

e = pd.read_csv(IN / "L3" / "raw_1402" / "Tehran_ERA5_daily_1402_1403.csv")
om = pd.read_csv(IN / "weather_daily_preserved_1403.csv").groupby("date_local").temperature_mean_C.mean()
j = e.set_index("date").t2m_mean_C.to_frame().join(om, how="inner")
delta = float((j.temperature_mean_C - j.t2m_mean_C).mean())
r = float(j.corr().iloc[0, 1])
print(f"bias correction: +{delta:.2f} C (n={len(j)} days of 1403, r={r:.3f})")

w = pd.DataFrame(dict(date_local=e.date, temperature_mean_C=e.t2m_mean_C + delta, temperature_min_C=e.t2m_min_C + delta,
                      temperature_max_C=e.t2m_max_C + delta, wind_speed_mean_kmh=e.wind10_ms * 3.6))
e.assign(bias_delta_C=delta).to_csv(IN / "weather_daily_era5_both.csv", index=False)
m2 = (w.date_local >= "2023-03-21") & (w.date_local < "2024-03-20")
m3 = (w.date_local >= "2024-03-20") & (w.date_local < "2025-03-21")
w[m2].to_csv(IN / "weather_daily_era5_1402.csv", index=False)
w[m3].to_csv(IN / "weather_daily_era5_1403.csv", index=False)
hdd = lambda s: (18 - s).clip(lower=0).sum()
print(f"days 1402: {m2.sum()}  1403: {m3.sum()}  |  HDD18 1402 {hdd(w[m2].temperature_mean_C):.0f}  "
      f"1403 {hdd(w[m3].temperature_mean_C):.0f}  (city point 1403 {hdd(om):.0f})")

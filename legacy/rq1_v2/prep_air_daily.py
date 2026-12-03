"""Station daily means -> the study-year file read by L3.
Input: the output of your air_means.py (daily means from the hourly AQCC files; one row per station, Jalali date and
pollutant, with columns station, date_jalali, year, month, day, pollutant, unit, daily_mean, valid_hours).
Usage: TEHRAN_YEAR=1402 python prep_air_daily.py <path to air_daily.csv>
Keeps the study year and the next one (Gregorian months straddle Jalali years). Days need >= 18 valid hours."""
import sys
import pandas as pd
from year_config import IN, YEAR, C

src = sys.argv[1] if len(sys.argv) > 1 else "../data/airm/air_daily.csv"
d = pd.read_csv(src)
d = d[d.year.isin([YEAR, YEAR + 1]) & (d.valid_hours >= 18) & (d.daily_mean >= 0)]
d.to_csv(IN / C["air_daily"], index=False)
print(IN / C["air_daily"], len(d), "rows", d.station.nunique(), "stations")

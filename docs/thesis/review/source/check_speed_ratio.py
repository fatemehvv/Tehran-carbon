# -*- coding: utf-8 -*-
"""Geometric mean of model / reported peak speed over the 22 districts (table 4-2, request د۹۴).

The peak-hour calibration of the traffic model (legacy/rq1_v2/l2_allocate.py) chooses the peak factor so that the mean
log of this ratio is close to 0; the script does not store the value of the final run, only the speeds per district
(L2_traffic_speed_check.csv, rounded to 0.1 km/h). The same file gives the rank correlation and the mean relative
error of table 4-2 (0.65 / 0.66 and 48 % / 50 %), which this script reproduces as a check.

    python check_speed_ratio.py            (from the repository root)
"""
import numpy as np
import pandas as pd

for year in (1402, 1403):
    s = pd.read_csv(f"legacy/rq1_v2/outputs/v2/{year}/L2/L2_traffic_speed_check.csv")
    r = s.model_peak_kmh / s.reported_peak_kmh
    lo = np.exp(np.log((s.model_peak_kmh - 0.05) / (s.reported_peak_kmh + 0.05)).mean())
    hi = np.exp(np.log((s.model_peak_kmh + 0.05) / (s.reported_peak_kmh - 0.05)).mean())
    print(f"{year}: geometric mean ratio {np.exp(np.log(r).mean()):.3f} (rounding of the speeds: {lo:.3f} to {hi:.3f}); "
          f"rank correlation {s.model_peak_kmh.rank().corr(s.reported_peak_kmh.rank()):.2f}; "
          f"mean relative error {(r - 1).abs().mean():.3f}")

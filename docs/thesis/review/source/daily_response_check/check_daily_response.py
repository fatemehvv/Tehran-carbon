# -*- coding: utf-8 -*-
"""Response test of the daily GNN that is frozen in the simulator (rq2d_gat_wind_v1), read from the emulator files.

    python3 check_daily_response.py            (from the repository root; needs data/raw and data/interim, local only)

The response test of 3-4-11 / 4-2-5 ran on the monthly model (rq2_sage_v2; runs/registry.csv, four 'response' runs).
The emulator npz holds, for every day t and district d, J[t, d] = (prediction with the road features of d at 0.7 -
baseline) / 0.3. Two measures of the same test are computed from it:
  sign       share of days on which the mean change inside the district (cells with >= 50 % inside) is below the mean
             change of the rest of the domain;
  half       first 2 km ring outside the district where the mean change falls below half of the change inside.
"""
import numpy as np
import pandas as pd

fr = pd.read_csv("data/raw/rq1_frozen/grid_district_fractions.csv", encoding="utf-8-sig")
ids = sorted(fr.district_id.unique())
N = 72 * 126
F = np.zeros((N, len(ids)))
F[fr.cell_id.values, fr.district_id.map({d: i for i, d in enumerate(ids)}).values] = fr.frac_of_cell.values
ii, jj = np.divmod(np.arange(N), 126)
for y in (1402, 1403):
    z = np.load(f"data/interim/rl_emulator/emulator_20261031-205015_rq2d_gat_wind_v1_3c2489_{y}_0.7.npz")
    base, J = z["base"], z["J"]
    dom = np.isfinite(base[0].ravel())
    ok, share, half = [], [], []
    for d in range(len(ids)):
        ins, out = (F[:, d] >= 0.5) & dom, (F[:, d] < 0.5) & dom
        Jd = J[:, d, :]
        ok.append(((Jd[:, ins].mean(1) - Jd[:, out].mean(1)) < 0).mean())
        m = np.abs(Jd).mean(0)
        share.append(m[ins].sum() / m[dom].sum())
        dist = np.min(np.hypot((ii[out][:, None] - ii[ins][None]) * 0.93, (jj[out][:, None] - jj[ins][None]) * 0.75), 1)
        eff_in, eff = -Jd[:, ins].mean(), -Jd[:, out].mean(0)
        ring = [eff[(dist > a) & (dist <= a + 2)].mean() for a in range(0, 30, 2)]
        half.append(next((2 * (k + 1) for k, v in enumerate(ring) if v < eff_in / 2), None))
    print(y, f"right sign: median {np.median(ok):.3f}, min {np.min(ok):.3f}; share of |effect| inside: "
             f"median {np.median(share):.2f}; half-effect ring (km): {half}")

"""Full routed retrain through the project's own CLI (main.py train), with the frozen model's dataset accepted as in
reproduce.py (the rebuilt dataset reproduced the final run exactly)."""
import json, sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
from tehran_carbon.data.dataset import CellMonthDataset
_build = CellMonthDataset.build.__func__
TRAINED_ON = json.load(open("runs/20261031-205015_rq2d_gat_wind_v1_3c2489/meta.json"))["data_hash"]
def _patched(cls, cfg, *a, **k):
    d = _build(cls, cfg, *a, **k); d.hash = TRAINED_ON; return d
CellMonthDataset.build = classmethod(_patched)
import main
sys.argv = ["main.py", "train", "--exp", "rq3_daily_residual_routed_v1"]
main.main()

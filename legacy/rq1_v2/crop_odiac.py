"""Crop ODIAC2025 global 1 km monthly GeoTIFFs to the Tehran window used by the model.

Download (NIES): https://db.cger.nies.go.jp/dataset/ODIAC/DL_odiac2025.html -> 1km_tiff/<year>/
  files odiac2025_1km_excl_intl_YYMM.tif.gz  (unit: tonne CARBON per cell per month; "excl_intl" = without
  international aviation/shipping, which is the right choice for a city)
Usage:
  python crop_odiac.py <folder with the .tif or .tif.gz files> <year>
  e.g.  python crop_odiac.py D:/odiac/2023 2023     -> inputs/odiac_2023/ODIAC_Tehran_2023_MM_tC.tif
Window = lon 51.0-51.7, lat 35.4-35.9 (84 x 60 cells of 1/120 deg), identical to the 2024 crops already in inputs/odiac/.
Needs rasterio (recommended) or, for uncompressed GeoTIFFs, tifffile.
"""
import gzip
import re
import shutil
import sys
from pathlib import Path

import numpy as np

import geo_lite as gl

W, N, NX, NY, RES = 51.0, 35.9, 84, 60, 1 / 120


def crop(path):
    try:
        import rasterio
        from rasterio.windows import from_bounds
        with rasterio.open(path) as r:
            win = from_bounds(W, N - NY * RES, W + NX * RES, N, r.transform).round_offsets().round_lengths()
            a = r.read(1, window=win).astype("float32")
            nod = r.nodata
    except ImportError:
        import tifffile
        with tifffile.TiffFile(str(path)) as t:
            tags = {k: v.value for k, v in t.pages[0].tags.items()}
        sx = tags[33550][0]; tp = tags[33922]
        x0 = tp[3] - tp[0] * sx; y0 = tp[4] + tp[1] * sx
        full = tifffile.memmap(str(path))          # works for uncompressed files (ODIAC .tif after gunzip)
        c0 = int(round((W - x0) / sx)); r0 = int(round((y0 - N) / sx))
        a = np.array(full[r0:r0 + NY, c0:c0 + NX], dtype="float32")
        nod = tags.get(42113)
    assert a.shape == (NY, NX), f"unexpected crop shape {a.shape}"
    if nod is not None:
        a = np.where(a == float(nod), 0, a)
    return a


def main(folder, year):
    folder = Path(folder)
    out = Path(__file__).resolve().parent / "inputs" / f"odiac_{year}" if str(year) != "2024" else Path(__file__).resolve().parent / "inputs" / "odiac"
    out.mkdir(parents=True, exist_ok=True)
    yy = str(year)[2:]
    files = sorted(folder.glob(f"odiac2025_1km_excl_intl_{yy}??.tif*"))
    if not files:
        sys.exit(f"no odiac2025_1km_excl_intl_{yy}MM.tif(.gz) files in {folder}")
    for f in files:
        mm = re.search(rf"_{yy}(\d\d)\.tif", f.name).group(1)
        src = f
        if f.suffix == ".gz":
            src = f.with_suffix("")
            if not src.exists():
                with gzip.open(f, "rb") as fi, open(src, "wb") as fo:
                    shutil.copyfileobj(fi, fo)
        a = crop(src)
        dst = out / f"ODIAC_Tehran_{year}_{mm}_tC.tif"
        gl.write_geotiff(dst, a, W, N, RES)
        print(dst.name, f"sum {a.sum() * 44 / 12 / 1e6:.3f} Mt CO2 in window")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])

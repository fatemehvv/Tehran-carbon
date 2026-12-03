"""geo_lite: minimal, dependency-free (numpy + matplotlib) replacement for the few GeoPandas/Shapely/rasterio
operations the RQ1 pipeline needs. Written because geopandas/shapely/pyproj/rasterio cannot be installed in this
sandbox. Every function is plain geometry and is tested against known values in test_geo_lite.py.

Conventions
  - Geometries are kept in lon/lat (EPSG:4326). A polygon is a list of rings, each ring an (n,2) float array
    (first ring = outer, others = holes). A multipolygon is a list of polygons.
  - Metric quantities (area, length, distance) are computed after projecting to UTM 39N (EPSG:32639) with the
    standard Transverse-Mercator series (Snyder 1987, eqs. 8-9 ... 8-15), accurate to mm in this zone.
"""
import json
import sqlite3
import struct
from pathlib import Path

import numpy as np
from matplotlib.path import Path as MplPath

# ----------------------------------------------------------------------------------------- projection
_A, _F = 6378137.0, 1 / 298.257223563
_E2 = _F * (2 - _F)
_EP2 = _E2 / (1 - _E2)
_K0, _LON0, _FE = 0.9996, np.radians(51.0), 500000.0


def utm39(lon, lat):
    """WGS84 lon/lat (deg) -> UTM zone 39N x, y (m). Vectorised."""
    lon = np.radians(np.asarray(lon, dtype=float)); lat = np.radians(np.asarray(lat, dtype=float))
    N = _A / np.sqrt(1 - _E2 * np.sin(lat) ** 2)
    T = np.tan(lat) ** 2
    Cc = _EP2 * np.cos(lat) ** 2
    A = (lon - _LON0) * np.cos(lat)
    e4, e6 = _E2 ** 2, _E2 ** 3
    M = _A * ((1 - _E2 / 4 - 3 * e4 / 64 - 5 * e6 / 256) * lat - (3 * _E2 / 8 + 3 * e4 / 32 + 45 * e6 / 1024) * np.sin(2 * lat)
              + (15 * e4 / 256 + 45 * e6 / 1024) * np.sin(4 * lat) - (35 * e6 / 3072) * np.sin(6 * lat))
    x = _FE + _K0 * N * (A + (1 - T + Cc) * A ** 3 / 6 + (5 - 18 * T + T ** 2 + 72 * Cc - 58 * _EP2) * A ** 5 / 120)
    y = _K0 * (M + N * np.tan(lat) * (A ** 2 / 2 + (5 - T + 9 * Cc + 4 * Cc ** 2) * A ** 4 / 24
                                      + (61 - 58 * T + T ** 2 + 600 * Cc - 330 * _EP2) * A ** 6 / 720))
    return x, y


# ----------------------------------------------------------------------------------------- readers
def _parse_wkb(b, off=0):
    """Return (geometry, new_offset). geometry = ('Point', (x,y)) | ('LineString', arr) | ('Polygon', [rings])
    | ('MultiLineString', [arr]) | ('MultiPolygon', [[rings]])."""
    bo = '<' if b[off] == 1 else '>'
    gtype = struct.unpack_from(bo + 'I', b, off + 1)[0] % 1000
    off += 5
    if gtype == 1:
        x, y = struct.unpack_from(bo + 'dd', b, off); return ('Point', (x, y)), off + 16
    if gtype == 2:
        n = struct.unpack_from(bo + 'I', b, off)[0]; off += 4
        a = np.frombuffer(b, dtype=bo + 'f8', count=2 * n, offset=off).reshape(n, 2).copy()
        return ('LineString', a), off + 16 * n
    if gtype == 3:
        nr = struct.unpack_from(bo + 'I', b, off)[0]; off += 4
        rings = []
        for _ in range(nr):
            n = struct.unpack_from(bo + 'I', b, off)[0]; off += 4
            rings.append(np.frombuffer(b, dtype=bo + 'f8', count=2 * n, offset=off).reshape(n, 2).copy()); off += 16 * n
        return ('Polygon', rings), off
    if gtype in (4, 5, 6):
        n = struct.unpack_from(bo + 'I', b, off)[0]; off += 4
        parts = []
        for _ in range(n):
            g, off = _parse_wkb(b, off); parts.append(g[1])
        return ({4: 'MultiPoint', 5: 'MultiLineString', 6: 'MultiPolygon'}[gtype], parts), off
    raise ValueError(f"WKB type {gtype} not supported")


def _gpkg_geom(blob):
    if blob is None:
        return None
    b = bytes(blob)
    assert b[:2] == b'GP'
    flags = b[3]
    env = (flags >> 1) & 7
    env_len = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[env]
    return _parse_wkb(b, 8 + env_len)[0]


def read_gpkg(path, table=None):
    """Read a GeoPackage table -> (list of attribute dicts, list of geometries)."""
    con = sqlite3.connect(str(path))
    if table is None:
        table = con.execute("select table_name from gpkg_contents").fetchone()[0]
    gcol = con.execute("select column_name from gpkg_geometry_columns where table_name=?", (table,)).fetchone()[0]
    cols = [r[1] for r in con.execute(f'pragma table_info("{table}")')]
    rows = con.execute(f'select * from "{table}"').fetchall()
    gi = cols.index(gcol)
    attrs = [{c: r[i] for i, c in enumerate(cols) if i != gi} for r in rows]
    geoms = [_gpkg_geom(r[gi]) for r in rows]
    return attrs, geoms


def read_geojson(path):
    g = json.loads(Path(path).read_text(encoding="utf-8"))
    attrs, geoms = [], []
    for f in g["features"]:
        attrs.append(f["properties"])
        geoms.append(_geojson_geom(f["geometry"]))
    return attrs, geoms


def _geojson_geom(gj):
    t = gj["type"]
    if t == "Polygon":
        return ('MultiPolygon', [[np.asarray(r, float)[:, :2] for r in gj["coordinates"]]])
    if t == "MultiPolygon":
        return ('MultiPolygon', [[np.asarray(r, float)[:, :2] for r in p] for p in gj["coordinates"]])
    if t == "LineString":
        return ('LineString', np.asarray(gj["coordinates"], float)[:, :2])
    if t == "Point":
        return ('Point', tuple(gj["coordinates"][:2]))
    raise ValueError(t)


def _ring_area_signed(r):
    x, y = r[:, 0], r[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def read_shp(path):
    """ESRI shapefile (polygon types 5/15/25) + dbf -> (attrs, geoms as MultiPolygon in file CRS)."""
    path = Path(path)
    b = path.read_bytes()
    off = 100
    geoms = []
    while off < len(b):
        rec_len = struct.unpack_from('>i', b, off + 4)[0] * 2
        c = off + 8
        st = struct.unpack_from('<i', b, c)[0]
        if st == 0:
            geoms.append(None)
        else:
            assert st in (5, 15, 25), st
            nparts, npts = struct.unpack_from('<ii', b, c + 36)
            parts = list(struct.unpack_from('<' + 'i' * nparts, b, c + 44))
            pts = np.frombuffer(b, dtype='<f8', count=2 * npts, offset=c + 44 + 4 * nparts).reshape(npts, 2).copy()
            rings = [pts[parts[i]:(parts[i + 1] if i + 1 < nparts else npts)] for i in range(nparts)]
            # shapefile: outer rings clockwise, holes counter-clockwise
            polys = []
            for r in rings:
                if _ring_area_signed(r) <= 0 or not polys:      # clockwise = outer
                    polys.append([r])
                else:
                    polys[-1].append(r)
            geoms.append(('MultiPolygon', polys))
        off += 8 + rec_len
    # dbf
    enc = 'utf-8'
    cpg = path.with_suffix('.cpg')
    if cpg.exists():
        enc = cpg.read_text().strip() or 'utf-8'
        if enc.upper() in ('UTF8', 'UTF-8'):
            enc = 'utf-8'
    d = path.with_suffix('.dbf').read_bytes()
    nrec, hlen, rlen = struct.unpack_from('<IHH', d, 4)
    fields = []
    p = 32
    while d[p] != 0x0D:
        name = d[p:p + 11].split(b'\x00')[0].decode('ascii', 'replace')
        ftype = chr(d[p + 11]); flen = d[p + 16]
        fields.append((name, ftype, flen)); p += 32
    attrs = []
    for i in range(nrec):
        r = d[hlen + i * rlen: hlen + (i + 1) * rlen]
        q = 1; a = {}
        for name, ftype, flen in fields:
            raw = r[q:q + flen]; q += flen
            s = raw.decode(enc, 'replace').strip()
            if ftype in 'NF':
                try:
                    a[name] = float(s) if s else None
                except ValueError:
                    a[name] = None
            else:
                a[name] = s
        attrs.append(a)
    return attrs, geoms


def read_geotiff(path):
    """-> (array [bands, rows, cols] float, transform dict(x0, y0, dx, dy) for the pixel CORNER at (0,0), nodata)."""
    import tifffile
    with tifffile.TiffFile(str(path)) as t:
        p = t.pages[0]
        tags = {k: v.value for k, v in p.tags.items()}
        try:
            a = p.asarray().astype(float)
        except ValueError:          # LZW needs imagecodecs (not installable here) -> OpenCV's libtiff
            import cv2, os
            os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
            a = cv2.imread(str(path), cv2.IMREAD_UNCHANGED).astype(float)
            if a.ndim == 3 and a.shape[2] == 3:
                a = a[:, :, ::-1]   # OpenCV returns 3-band images as BGR: restore file band order
            assert not (a.ndim == 3 and a.shape[2] == 4), "4-band order ambiguous under OpenCV"
    sx, sy = tags[33550][0], tags[33550][1]
    tp = tags[33922]
    x0 = tp[3] - tp[0] * sx; y0 = tp[4] + tp[1] * sy
    nod = tags.get(42113)
    nod = float(nod) if nod not in (None, '') else None
    if a.ndim == 3 and a.shape[2] < a.shape[0]:   # (rows, cols, bands) -> (bands, rows, cols)
        a = np.moveaxis(a, 2, 0)
    if a.ndim == 2:
        a = a[None]
    return a, dict(x0=x0, y0=y0, dx=sx, dy=sy), nod


# ----------------------------------------------------------------------------------------- geometry helpers
def polygons_of(geom):
    """Any polygonal geometry -> list of polygons (each a list of rings)."""
    if geom is None:
        return []
    t, g = geom
    if t == 'Polygon':
        return [g]
    if t == 'MultiPolygon':
        return g
    raise ValueError(t)


def polygon_area_m2(polys):
    """Area in m2 of a list of polygons in lon/lat (outer minus holes)."""
    tot = 0.0
    for poly in polys:
        for k, r in enumerate(poly):
            x, y = utm39(r[:, 0], r[:, 1])
            a = abs(_ring_area_signed(np.c_[x, y]))
            tot += a if k == 0 else -a
    return tot


def points_in_polys(px, py, polys):
    """Even-odd point-in-polygon for many points against a list of polygons (lon/lat)."""
    px = np.asarray(px, float); py = np.asarray(py, float)
    pts = np.c_[px, py]
    inside = np.zeros(len(px), bool)
    for poly in polys:
        r0 = poly[0]
        bb = (px >= r0[:, 0].min()) & (px <= r0[:, 0].max()) & (py >= r0[:, 1].min()) & (py <= r0[:, 1].max())
        if not bb.any():
            continue
        idx = np.nonzero(bb)[0]
        acc = np.zeros(len(idx), bool)
        for r in poly:
            acc ^= MplPath(r).contains_points(pts[idx])
        inside[idx] |= acc
    return inside


def _clip_ring_rect(ring, xmin, ymin, xmax, ymax):
    """Sutherland-Hodgman clip of a (possibly concave) ring against an axis-aligned rectangle. Area-exact."""
    out = ring[:-1] if np.allclose(ring[0], ring[-1]) else ring
    for edge in range(4):
        if len(out) == 0:
            break
        inp = out; out = []
        n = len(inp)
        for i in range(n):
            P, Q = inp[i - 1], inp[i]
            if edge == 0:   fP, fQ = P[0] >= xmin, Q[0] >= xmin
            elif edge == 1: fP, fQ = P[0] <= xmax, Q[0] <= xmax
            elif edge == 2: fP, fQ = P[1] >= ymin, Q[1] >= ymin
            else:           fP, fQ = P[1] <= ymax, Q[1] <= ymax
            if fQ:
                if not fP:
                    out.append(_isect(P, Q, edge, xmin, ymin, xmax, ymax))
                out.append(Q)
            elif fP:
                out.append(_isect(P, Q, edge, xmin, ymin, xmax, ymax))
        out = np.array(out) if out else np.zeros((0, 2))
    return out


def _isect(P, Q, edge, xmin, ymin, xmax, ymax):
    if edge in (0, 1):
        x = xmin if edge == 0 else xmax
        t = (x - P[0]) / (Q[0] - P[0]); return np.array([x, P[1] + t * (Q[1] - P[1])])
    y = ymin if edge == 2 else ymax
    t = (y - P[1]) / (Q[1] - P[1]); return np.array([P[0] + t * (Q[0] - P[0]), y])


class Grid:
    """Regular lon/lat grid; cell (row, col) with row 0 at the NORTH edge, cell_id = row*nx + col."""

    def __init__(self, west, south, east, north, res):
        self.w, self.s, self.e, self.n, self.res = west, south, east, north, res
        self.nx = int(round((east - west) / res)); self.ny = int(round((north - south) / res))

    def cell_bounds(self, row, col):
        return (self.w + col * self.res, self.n - (row + 1) * self.res, self.w + (col + 1) * self.res, self.n - row * self.res)

    def cell_of(self, lon, lat):
        col = np.floor((np.asarray(lon) - self.w) / self.res).astype(int)
        row = np.floor((self.n - np.asarray(lat)) / self.res).astype(int)
        ok = (col >= 0) & (col < self.nx) & (row >= 0) & (row < self.ny)
        return np.where(ok, row * self.nx + col, -1)

    def cell_area_m2(self, row, col):
        x0, y0, x1, y1 = self.cell_bounds(row, col)
        r = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]])
        return polygon_area_m2([[r]])

    def polygon_cell_areas(self, polys):
        """Area (m2) of the intersection of a polygon set with every grid cell it touches -> dict cell_id -> m2."""
        res = {}
        for poly in polys:
            r0 = poly[0]
            c0 = max(int(np.floor((r0[:, 0].min() - self.w) / self.res)), 0)
            c1 = min(int(np.floor((r0[:, 0].max() - self.w) / self.res)), self.nx - 1)
            rr0 = max(int(np.floor((self.n - r0[:, 1].max()) / self.res)), 0)
            rr1 = min(int(np.floor((self.n - r0[:, 1].min()) / self.res)), self.ny - 1)
            for row in range(rr0, rr1 + 1):
                for col in range(c0, c1 + 1):
                    b = self.cell_bounds(row, col)
                    a = 0.0
                    for k, r in enumerate(poly):
                        cl = _clip_ring_rect(r, *b)
                        if len(cl) >= 3:
                            x, y = utm39(cl[:, 0], cl[:, 1])
                            ar = abs(_ring_area_signed(np.c_[x, y]))
                            a += ar if k == 0 else -ar
                    if a > 1e-6:
                        cid = row * self.nx + col
                        res[cid] = res.get(cid, 0.0) + a
        return res

    def line_cell_lengths(self, line):
        """Split a polyline (n,2 lon/lat) at grid lines -> dict cell_id -> length (m, UTM)."""
        out = {}
        for i in range(len(line) - 1):
            P, Q = line[i], line[i + 1]
            ts = [0.0, 1.0]
            for dim, origin, sign in ((0, self.w, 1), (1, self.n, -1)):
                a, b = P[dim], Q[dim]
                if a == b:
                    continue
                k0 = (min(a, b) - origin) / self.res * sign
                k1 = (max(a, b) - origin) / self.res * sign
                lo, hi = sorted((k0, k1))
                for k in range(int(np.ceil(lo)), int(np.floor(hi)) + 1):
                    v = origin + sign * k * self.res
                    t = (v - a) / (b - a)
                    if 0 < t < 1:
                        ts.append(t)
            ts = np.unique(ts)
            pts = P[None, :] + ts[:, None] * (Q - P)[None, :]
            x, y = utm39(pts[:, 0], pts[:, 1])
            seg = np.hypot(np.diff(x), np.diff(y))
            mid = (pts[:-1] + pts[1:]) / 2
            cid = self.cell_of(mid[:, 0], mid[:, 1])
            for c, L in zip(cid, seg):
                if c >= 0 and L > 0:
                    out[c] = out.get(c, 0.0) + L
        return out


def line_length_m(line):
    x, y = utm39(line[:, 0], line[:, 1])
    return float(np.hypot(np.diff(x), np.diff(y)).sum())


def line_midpoint(line):
    """Point halfway along a polyline (lon/lat)."""
    x, y = utm39(line[:, 0], line[:, 1])
    seg = np.hypot(np.diff(x), np.diff(y)); cs = np.r_[0, np.cumsum(seg)]
    h = cs[-1] / 2
    i = min(np.searchsorted(cs, h) - 1, len(seg) - 1); i = max(i, 0)
    t = 0 if seg[i] == 0 else (h - cs[i]) / seg[i]
    return line[i] + t * (line[i + 1] - line[i])


def representative_point(polys):
    """A point guaranteed inside the polygon set (largest polygon): horizontal scan line through the bbox middle."""
    best = max(polys, key=lambda p: abs(_ring_area_signed(p[0])))
    r = best[0]
    ys = np.linspace(r[:, 1].min(), r[:, 1].max(), 7)[1:-1]
    for y in sorted(ys, key=lambda v: abs(v - (r[:, 1].min() + r[:, 1].max()) / 2)):
        xs = []
        for ring in best:
            a, b = ring[:-1], ring[1:]
            m = ((a[:, 1] <= y) & (b[:, 1] > y)) | ((b[:, 1] <= y) & (a[:, 1] > y))
            t = (y - a[m, 1]) / (b[m, 1] - a[m, 1])
            xs += list(a[m, 0] + t * (b[m, 0] - a[m, 0]))
        xs = np.sort(xs)
        if len(xs) >= 2:
            seg = np.diff(xs)[::2]
            j = int(np.argmax(seg))
            return np.array([(xs[2 * j] + xs[2 * j + 1]) / 2, y])
    return r.mean(axis=0)


def centroid(polys):
    """Area-weighted centroid (lon/lat) of a polygon set (outer rings minus holes)."""
    A = Cx = Cy = 0.0
    for poly in polys:
        for k, r in enumerate(poly):
            x, y = r[:, 0], r[:, 1]
            cr = x * np.roll(y, -1) - np.roll(x, -1) * y
            a = cr.sum() / 2
            if a == 0:
                continue
            cx = ((x + np.roll(x, -1)) * cr).sum() / (6 * a)
            cy = ((y + np.roll(y, -1)) * cr).sum() / (6 * a)
            s = abs(a) * (1 if k == 0 else -1)
            A += s; Cx += s * cx; Cy += s * cy
    return np.array([Cx / A, Cy / A])


# ----------------------------------------------------------------------------------------- writers
def _wkb(gtype, coords):
    """gtype: 'Point' (x,y) | 'LineString' (n,2) | 'MultiPolygon' [[ring,...],...] -> little-endian WKB bytes."""
    if gtype == 'Point':
        return struct.pack('<BIdd', 1, 1, float(coords[0]), float(coords[1]))
    if gtype == 'LineString':
        a = np.asarray(coords, float)
        return struct.pack('<BII', 1, 2, len(a)) + a.astype('<f8').tobytes()
    if gtype == 'MultiPolygon':
        out = struct.pack('<BII', 1, 6, len(coords))
        for poly in coords:
            out += struct.pack('<BII', 1, 3, len(poly))
            for r in poly:
                r = np.asarray(r, float)
                if not np.allclose(r[0], r[-1]):
                    r = np.vstack([r, r[:1]])
                out += struct.pack('<I', len(r)) + r.astype('<f8').tobytes()
        return out
    raise ValueError(gtype)


def _bounds(gtype, coords):
    if gtype == 'Point':
        return coords[0], coords[0], coords[1], coords[1]
    pts = np.asarray(coords, float) if gtype == 'LineString' else np.vstack([np.asarray(r, float) for p in coords for r in p])
    return pts[:, 0].min(), pts[:, 0].max(), pts[:, 1].min(), pts[:, 1].max()


def write_gpkg(path, table, df, gtype, geoms):
    """Write one feature table (EPSG:4326) to an OGC GeoPackage 1.2 file readable by QGIS/GeoPandas.
    df: pandas DataFrame of attributes (int/float/str); geoms: list of geometries for gtype (see _wkb)."""
    import pandas as pd
    path = Path(path)
    if path.exists():
        path.unlink()
    con = sqlite3.connect(str(path))
    con.execute("PRAGMA application_id = 1196444487")      # 'GPKG'
    con.execute("PRAGMA user_version = 10200")
    con.executescript("""
    CREATE TABLE gpkg_spatial_ref_sys (srs_name TEXT NOT NULL, srs_id INTEGER NOT NULL PRIMARY KEY, organization TEXT NOT NULL,
      organization_coordsys_id INTEGER NOT NULL, definition TEXT NOT NULL, description TEXT);
    CREATE TABLE gpkg_contents (table_name TEXT NOT NULL PRIMARY KEY, data_type TEXT NOT NULL, identifier TEXT UNIQUE,
      description TEXT DEFAULT '', last_change DATETIME NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
      min_x DOUBLE, min_y DOUBLE, max_x DOUBLE, max_y DOUBLE, srs_id INTEGER);
    CREATE TABLE gpkg_geometry_columns (table_name TEXT NOT NULL, column_name TEXT NOT NULL, geometry_type_name TEXT NOT NULL,
      srs_id INTEGER NOT NULL, z TINYINT NOT NULL, m TINYINT NOT NULL, CONSTRAINT pk_geom_cols PRIMARY KEY (table_name, column_name));
    """)
    wgs = ('GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563]],PRIMEM["Greenwich",0],'
           'UNIT["degree",0.0174532925199433],AUTHORITY["EPSG","4326"]]')
    con.executemany("INSERT INTO gpkg_spatial_ref_sys VALUES (?,?,?,?,?,?)", [
        ("Undefined cartesian SRS", -1, "NONE", -1, "undefined", None),
        ("Undefined geographic SRS", 0, "NONE", 0, "undefined", None),
        ("WGS 84 geodetic", 4326, "EPSG", 4326, wgs, None)])
    cols = []
    for c in df.columns:
        k = df[c].dtype.kind
        cols.append((c, "INTEGER" if k in "iub" else "REAL" if k == "f" else "TEXT"))
    coldef = ", ".join(f'"{c}" {t}' for c, t in cols)
    con.execute(f'CREATE TABLE "{table}" (fid INTEGER PRIMARY KEY AUTOINCREMENT, geom {gtype.upper()}{", " + coldef if cols else ""})')
    allb = []
    rows = []
    for (_, r), g in zip(df.iterrows(), geoms):
        b = _bounds(gtype, g); allb.append(b)
        blob = b"GP" + bytes([0, 0b00000011]) + struct.pack("<i", 4326) + struct.pack("<4d", *b) + _wkb(gtype, g)
        vals = []
        for c, t in cols:
            v = r[c]
            if v is None or (isinstance(v, float) and np.isnan(v)) or (not isinstance(v, str) and pd.isna(v)):
                vals.append(None)
            elif t == "INTEGER":
                vals.append(int(v))
            elif t == "REAL":
                vals.append(float(v))
            else:
                vals.append(str(v))
        rows.append([sqlite3.Binary(blob)] + vals)
    q = ",".join("?" * (1 + len(cols)))
    names = ",".join(['geom'] + [f'"{c}"' for c, _ in cols])
    con.executemany(f'INSERT INTO "{table}" ({names}) VALUES ({q})', rows)
    allb = np.array(allb)
    con.execute("INSERT INTO gpkg_contents (table_name,data_type,identifier,min_x,min_y,max_x,max_y,srs_id) VALUES (?,?,?,?,?,?,?,?)",
                (table, "features", table, allb[:, 0].min(), allb[:, 2].min(), allb[:, 1].max(), allb[:, 3].max(), 4326))
    con.execute("INSERT INTO gpkg_geometry_columns VALUES (?,?,?,?,?,?)", (table, "geom", gtype.upper(), 4326, 0, 0))
    con.commit(); con.close()


def write_geotiff(path, array, x0, y0, res, nodata=None):
    """Single-band float32 GeoTIFF in EPSG:4326 (x0,y0 = upper-left corner), readable by rasterio/QGIS."""
    import tifffile
    geokeys = (1, 1, 0, 3, 1024, 0, 1, 2, 1025, 0, 1, 1, 2048, 0, 1, 4326)
    extratags = [(33550, 'd', 3, (res, res, 0.0)), (33922, 'd', 6, (0.0, 0.0, 0.0, x0, y0, 0.0)), (34735, 'H', len(geokeys), geokeys)]
    if nodata is not None:
        extratags.append((42113, 's', 0, str(nodata)))
    tifffile.imwrite(str(path), np.asarray(array, dtype='float32'), extratags=extratags, compression='zlib')

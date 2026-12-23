"""Baseline transport and emissions of one study year on the D municipal districts (inputs of the RQ3 simulator).

All quantities come from the RQ1 frozen outputs and the transport tables (settings: rl in the rq3 experiments; see
docs/preregistration_rq3.md):
  C (D, D)        restricted car vehicle trips o -> d of a typical day (gravity OD of RQ1)
  L (D, D)        trip distance in km
  m (12,)         typical days per month of car activity: annual x gasoline_share_t (sums to the days of the year)
  ef              t CO2 per car vehicle-km, calibrated so that the baseline reproduces the car share (L1) of the
                  road CO2 inside the districts
  bus_*           annual CO2 / energy of the municipal buses, their service share and riders per day by district
  road_co2 (12, D) road CO2 of each district and month (L2 grid x monthly profile), road_mj (12,) road fuel energy
  h_free, h0 (D,) hours per km at free flow (VKT-weighted over the district's links) and at the reported speed
Travel time per km of a district whose car volume is scaled by x: h_free + (h0 - h_free) x^eta, i.e. the delay
changes with elasticity eta (congestion-charge evidence: London, Stockholm).
Vehicle-km of a trip go to the districts (rl.km_split): "halves" (default, the thesis runs) half to the origin and half
to the destination; "routed" (sensitivity check, request d199) along the fastest path of the RQ1 road links in the
baseline daily speed, between sampled link nodes of the two districts (route_shares); a trip keeps its OD distance L,
only its split over the districts changes, so the city total (and the car CO2) is the same in both.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import Config
from ..utils.calendar import JalaliYear


class CityTransport:
    def __init__(self, ids, C, L, m, days, hdd, ef, bus_co2, bus_mj, bus_share, bus_riders, road_co2, road_mj, speed,
                 h_free, h0):
        self.ids, self.C, self.L = list(ids), np.asarray(C, float), np.asarray(L, float)
        self.m, self.days, self.hdd = np.asarray(m, float), np.asarray(days, float), np.asarray(hdd, float)
        self.ef, self.bus_co2, self.bus_mj = float(ef), float(bus_co2), float(bus_mj)
        self.bus_share, self.bus_riders = np.asarray(bus_share, float), np.asarray(bus_riders, float)
        self.road_co2, self.road_mj, self.speed = np.asarray(road_co2, float), np.asarray(road_mj, float), float(speed)
        self.h0 = np.asarray(h0, float)
        self.h_free = np.minimum(np.asarray(h_free, float), self.h0)        # no negative delay
        self.D = len(self.ids)
        self.route = None                                                   # (D, D, D) km shares, None = halves
        self.T = len(self.m)                                                # steps of an episode
        self.month = np.arange(1, 13) if self.T == 12 else None             # Jalali month of every step

    @staticmethod
    def daily_months(year: int) -> np.ndarray:
        """Jalali month (1..12) of every day of a year."""
        return np.repeat(np.arange(1, 13), JalaliYear(year).days)

    def daily(self) -> "CityTransport":
        """The same year in daily steps: every monthly quantity is spread evenly over the days of its month."""
        k = np.repeat(np.arange(12), self.days.astype(int))
        per = self.days[k]
        d = CityTransport(self.ids, self.C, self.L, self.m[k] / per, np.ones(len(k)), self.hdd[k] / per, self.ef,
                          self.bus_co2, self.bus_mj, self.bus_share, self.bus_riders, self.road_co2[k] / per[:, None],
                          self.road_mj[k] / per, self.speed, self.h_free, self.h0)
        d.month = k + 1
        d.route = self.route
        return d

    def time_ratio(self, x: np.ndarray, eta: float) -> np.ndarray:
        """(D,) travel time per km relative to the baseline, for a car-volume ratio x of each district."""
        return (self.h_free + (self.h0 - self.h_free) * np.asarray(x, float) ** eta) / self.h0

    def vkt_by_district(self, trips: np.ndarray) -> np.ndarray:
        """(D,) vehicle-km of an (o, d) trip matrix, half to the origin and half to the destination district."""
        v = trips * self.L
        if self.route is not None:
            return np.einsum("od,odk->k", v, self.route)
        return 0.5 * (v.sum(1) + v.sum(0))

    @staticmethod
    def route_shares(links: pd.DataFrame, ids: list[str], cols: dict, nodes: int = 10, seed: int = 0) -> np.ndarray:
        """(D, D, D) share of the km of a trip o -> d driven in each district k (rows sum to 1 over k): fastest paths
        (length / baseline daily speed, undirected) between `nodes` link nodes sampled in o and in d (by link length,
        largest connected part of the network), averaged over the node pairs; km outside the districts are left out."""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components, dijkstra
        col = {d: i for i, d in enumerate(ids)}
        lk = links[(links[cols["length"]] > 0) & (links[cols["day_speed"]] > 0)]
        node = {n: i for i, n in enumerate(pd.unique(lk[["u", "v"]].values.ravel()))}
        u, v = lk["u"].map(node).values, lk["v"].map(node).values
        km = lk[cols["length"]].values.astype(float)
        dist = lk[cols["district"]].map(col).fillna(-1).astype(int).values
        n = len(node)
        w = km / lk[cols["day_speed"]].values                              # hours at the baseline daily speed
        edge = {}                                                          # fastest link of every node pair
        for a, b, wt, k, dd in zip(u, v, w, km, dist):
            for key in ((a, b), (b, a)):
                if key not in edge or wt < edge[key][0]:
                    edge[key] = (wt, k, dd)
        ab = np.array(list(edge.keys()))
        G = coo_matrix((np.array([e[0] for e in edge.values()]), (ab[:, 0], ab[:, 1])), shape=(n, n)).tocsr()
        _, comp = connected_components(G, directed=False)
        main = np.bincount(comp).argmax()
        rng = np.random.default_rng(seed)
        D = len(ids)
        picks = []
        for k in range(D):
            sel = np.flatnonzero((dist == k) & (comp[u] == main))
            p = km[sel] / km[sel].sum()
            picks.append(u[rng.choice(sel, nodes, replace=True, p=p)])
        src = np.concatenate(picks)
        _, pred = dijkstra(G, directed=False, indices=src, return_predecessors=True)
        W = np.zeros((D, D, D))
        for o in range(D):
            for i in range(nodes):
                row = pred[o * nodes + i]
                for d in range(D):
                    for t in picks[d]:
                        acc, x = np.zeros(D), t
                        while row[x] >= 0:
                            _, k, dd = edge[(row[x], x)]
                            if dd >= 0:
                                acc[dd] += k
                            x = row[x]
                        if acc.sum() == 0:                                 # same node: all in the district
                            acc[d] = 1.0
                        W[o, d] += acc / acc.sum()
        return W / (nodes * nodes)

    @classmethod
    def from_config(cls, cfg: dict, year: int, F: np.ndarray, ids: list[str]) -> "CityTransport":
        """F (N cells x D districts): cell-district shares of the analysis grid; ids: district ids in F's order."""
        r, raw, y = cfg["rl"], Config.path(cfg, "raw"), int(year)
        col = {d: i for i, d in enumerate(ids)}
        jy = JalaliYear(y)
        days = np.array(jy.days, float)

        o = r["od"]
        od = pd.read_csv(raw / o["file"].format(year=y), encoding="utf-8-sig")
        od = od[od[o["origin"]].isin(col) & od[o["destination"]].isin(col)]
        i, j = od[o["origin"]].map(col).values, od[o["destination"]].map(col).values
        C, L = np.zeros((len(ids),) * 2), np.zeros((len(ids),) * 2)
        C[i, j] = od[o["restricted"]].sum(axis=1).values
        L[i, j] = od[o["distance"]].values

        p = r["profile"]
        prof = pd.read_csv(raw / p["file"].format(year=y), encoding="utf-8-sig").sort_values(p["month"])
        share = prof[p["share"]].values.astype(float)
        m = share * days.sum()

        s = r["l1_lines"]
        lines = pd.read_csv(raw / s["file"].format(year=y), encoding="utf-8-sig")
        lines = lines[lines[s["sector_column"]] == s["sector"]]
        by = lines.groupby(s["subsector_column"])[[s["activity_column"], s["co2_column"]]].sum()
        factors = cfg["inventory"]["l1"]["factors"]
        mj = {k: by.loc[k, s["activity_column"]] * float(s["activity_scale"]) * float(np.prod([factors[f][0] for f in fs]))
              for k, fs in s["energy_factors"].items()}
        car_share = by.loc[s["car"], s["co2_column"]].sum() / by[s["co2_column"]].sum()

        c = r["city"]
        city = pd.read_csv(raw / c["file"], encoding="utf-8-sig").set_index(c["year"]).loc[y]
        t = r["district_trips"]
        dt = pd.read_csv(raw / t["file"], encoding="utf-8-sig")
        dt = dt[dt[t["year"]] == y].set_index(t["district"])[t["attraction"]].reindex(ids)
        if dt.isna().any():
            raise ValueError(f"district trips of {y} miss {list(dt.index[dt.isna()])}")
        bus_share = (dt / dt.sum()).values
        bus_riders = float(city[c["trips_M"]]) * 1e6 * float(city[c["bus_share"]]) * bus_share

        g = r["road_grid"]
        grid = pd.read_csv(raw / g["file"].format(year=y), encoding="utf-8-sig").sort_values(g["cell"])
        road = np.zeros(F.shape[0])
        road[grid[g["cell"]].values] = grid[g["column"]].values
        road_co2 = share[:, None] * (road @ F)[None]
        road_mj = share * sum(mj.values())
        # the baseline OD reproduces the car share of the road CO2 inside the districts
        ef = car_share * road_co2.sum() / (days.sum() * (C * L).sum())

        # speeds: free flow from the RQ1 links (VKT-weighted), congested = the REPORTED district speed (the RQ1
        # assignment is far too congested in the centre: modelled 6-10 km/h vs reported 13-27 km/h)
        k = r["links"]
        lk = pd.read_csv(raw / k["file"].format(year=y), encoding="utf-8-sig")
        lk = lk[lk[k["district"]].isin(col) & (lk[k["free_speed"]] > 0)]
        w, d = (lk[k["volume"]] * lk[k["length"]]).values, lk[k["district"]].map(col).values
        h_free = np.bincount(d, w / lk[k["free_speed"]].values, len(ids)) / np.maximum(np.bincount(d, w, len(ids)), 1e-12)
        v = r["district_speeds"]
        rep = pd.read_csv(raw / v["file"].format(year=y), encoding="utf-8-sig", index_col=0)[v["speed"]].reindex(ids)
        if rep.isna().any():
            raise ValueError(f"reported speeds of {y} miss {list(rep.index[rep.isna()])}")
        out = cls(ids, C, L, m, days, prof[p["hdd"]].values, ef, by.loc[s["bus"], s["co2_column"]], mj[s["bus"]],
                  bus_share, bus_riders, road_co2, road_mj, city[c["speed"]], h_free, 1 / rep.values)
        if r.get("km_split", "halves") == "routed":
            cache = Config.path(cfg, "interim") / "rl_routes" / f"routes_{y}.npy"
            if cache.exists():
                out.route = np.load(cache)
            else:
                rt = r["routes"]
                out.route = cls.route_shares(pd.read_csv(raw / k["file"].format(year=y), encoding="utf-8-sig"), ids,
                                             dict(length=k["length"], district=k["district"], day_speed=rt["day_speed"]),
                                             int(rt["nodes"]), int(rt["seed"]))
                cache.parent.mkdir(parents=True, exist_ok=True)
                np.save(cache, out.route)
        elif r.get("km_split", "halves") != "halves":
            raise ValueError(f"rl.km_split must be halves or routed, not {r['km_split']}")
        return out

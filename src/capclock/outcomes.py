"""Forward returns, move into the event, matched random controls and permutation tests."""
from __future__ import annotations
import numpy as np
import pandas as pd

COST_BPS = 13.0
HORIZONS = {"1h": 60, "4h": 240, "24h": 1440}
INTO = {"in1h": 60, "in4h": 240}
SEED = 20261204
N_PERM = 10_000


def sign(side) -> np.ndarray:
    return np.where(np.asarray(side) == "long", 1.0, -1.0)


def measure(P, coin: str, minute: int, d: float) -> dict:
    """Signed returns (bps) for an event or control at event minute `minute`."""
    e = minute + 1                      # entry one minute after the event minute
    p0 = P.at(coin, e)
    out = {}
    for k, h in HORIZONS.items():
        if e + h > P.m1:
            out[k] = np.nan
        else:
            out[k] = d * (P.at(coin, e + h) / p0 - 1) * 1e4
    pe = P.at(coin, minute)
    for k, h in INTO.items():
        out[k] = d * (pe / P.at(coin, minute - h) - 1) * 1e4 if minute - h >= P.m0 else np.nan
    return out


def evaluate(P, ev: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for r in ev.itertuples():
        m = int(r.ts // 60000)
        d = float(sign([r.side])[0])
        rows.append({**measure(P, r.coin, m, d), "minute": m})
    return pd.concat([ev.reset_index(drop=True), pd.DataFrame(rows)], axis=1)


def control_pools(P, ev: pd.DataFrame, lo: int, hi: int, all_events: pd.DataFrame) -> list:
    """For each event, the array of eligible control minutes (lo..hi, inclusive minute range of the evaluation period)."""
    pools = []
    ev_min = {c: (g["ts"].to_numpy() // 60000) for c, g in all_events.groupby("coin")}
    for r in ev.itertuples():
        m = int(r.ts // 60000)
        v = P.vol60(r.coin)
        vi = v[m - P.m0]
        grid = np.arange(lo, hi + 1)
        idx = grid - P.m0
        ok = P.traded[r.coin][idx] & ((grid // 60) % 24 == (m // 60) % 24) & np.isfinite(v[idx])
        for c0 in ev_min.get(r.coin, []):
            ok &= np.abs(grid - c0) > 60
        pool = None
        for band in (0.25, 0.5):
            sel = ok & (np.abs(v[idx] / vi - 1) <= band) if np.isfinite(vi) and vi > 0 else np.zeros_like(ok)
            if sel.sum() >= 5:
                pool = grid[sel]
                break
        pools.append(pool)
    return pools


def perm_test(P, ev: pd.DataFrame, pools: list, col: str, rng) -> dict:
    """Event mean of `col` against means of one random matched control per event."""
    use = [i for i in range(len(ev)) if pools[i] is not None and np.isfinite(ev[col].iloc[i])]
    if len(use) < 3:
        return dict(n=len(use), n_dropped=len(ev) - len(use))
    x = ev[col].to_numpy()[use]
    # precompute the control outcome of every candidate minute once
    cand = []
    for i in use:
        r = ev.iloc[i]
        d = float(sign([r["side"]])[0])
        vals = np.array([measure(P, r["coin"], int(m), d)[col] for m in pools[i]])
        vals = vals[np.isfinite(vals)]
        cand.append(vals)
    keep = [j for j, c in enumerate(cand) if len(c) > 0]
    x = x[keep]; cand = [cand[j] for j in keep]
    draws = np.empty((N_PERM, len(cand)))
    for j, c in enumerate(cand):
        draws[:, j] = c[rng.integers(0, len(c), N_PERM)]
    null = draws.mean(axis=1)
    mu = x.mean()
    nm = null.mean()
    p = float((np.abs(null - nm) >= abs(mu - nm)).mean())
    p = max(p, 1.0 / N_PERM)
    bs = rng.choice(x, (N_PERM, len(x))).mean(axis=1)
    return dict(n=len(x), n_dropped=len(ev) - len(x), mean_bps=float(mu), control_mean_bps=float(nm),
                ci95_bps=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], p_raw=p,
                hit_rate=float((x > 0).mean()))


def holm(ps: dict) -> dict:
    items = sorted(ps.items(), key=lambda kv: kv[1])
    m, out, run = len(items), {}, 0.0
    for i, (k, p) in enumerate(items):
        run = max(run, min(1.0, (m - i) * p))
        out[k] = run
    return out

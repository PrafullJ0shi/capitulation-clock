"""Event definition. The numbers live in PARAMS and are copied into PREREGISTRATION.md before any outcome is read.

A fill by a followed wallet is a 'closing fill' when its direction is Close Long or Close Short and it is not a
liquidation. Its entry price is recovered from the fill itself:
    Close Long : realized_pnl = (px - entry) * size   ->  entry = px - pnl / size
    Close Short: realized_pnl = (entry - px) * size   ->  entry = px + pnl / size
'Underwater' u is how far the exit is on the wrong side of entry, as a fraction of entry (positive = loss).
  stop-out fill   : u >= UNDERWATER      (a losing close)
  profit-take fill: u <= -UNDERWATER     (a winning close of the same size of move)
A cluster is an event when, among the fills of one kind, one coin and one side, inside the trailing WINDOW_MIN
minutes there are at least MIN_WALLETS different wallets and at least MIN_NOTIONAL dollars closed.
The event time is the time of the fill that completes the cluster, so nothing after it is used.
After an event the same coin and side is silent for COOLDOWN_MIN minutes and the window restarts.
"""
from __future__ import annotations
import numpy as np
import pandas as pd

PARAMS = dict(
    underwater=0.01,        # exit is at least 1% beyond entry
    min_wallets=3,          # different wallets
    min_notional=100_000.0,  # USD closed inside the window
    window_min=30,
    cooldown_min=60,
    min_fill_notional=1_000.0,  # ignore dust closes
)
SPLIT_UTC = "2026-11-03T00:00:00Z"   # early period before, holdout from this instant
SPLIT_MS = 1793664000000


def closing_fills(f: pd.DataFrame, p: dict = PARAMS) -> pd.DataFrame:
    """Return closing fills with columns: ts, coin, address, side ('long'|'short' = side of the closed position),
    u (underwater fraction), notional."""
    d = f[f["direction"].isin(["Close Long", "Close Short"]) & (~f["is_liquidation"].fillna(False).astype(bool)) & (f["size"] > 0)].copy().reset_index(drop=True)
    d["notional"] = d["price"] * d["size"]
    d = d[d["notional"] >= p["min_fill_notional"]].reset_index(drop=True)
    long_ = (d["direction"] == "Close Long").to_numpy()
    pnl_u = (d["realized_pnl"] / d["size"]).to_numpy()
    px = d["price"].to_numpy()
    entry = np.where(long_, px - pnl_u, px + pnl_u)
    d["entry"] = entry
    d["u"] = np.where(long_, (entry - px) / entry, (px - entry) / entry)
    d["side"] = np.where(long_, "long", "short")
    d = d[d["entry"] > 0]
    return d[["ts", "coin", "address", "side", "u", "notional", "price"]].sort_values("ts").reset_index(drop=True)


def detect(c: pd.DataFrame, kind: str, p: dict = PARAMS) -> pd.DataFrame:
    """kind = 'stop' (losing closes) or 'take' (winning closes). Returns one row per event."""
    sel = c[c["u"] >= p["underwater"]] if kind == "stop" else c[c["u"] <= -p["underwater"]]
    win, cool = p["window_min"] * 60_000, p["cooldown_min"] * 60_000
    rows = []
    for (coin, side), g in sel.groupby(["coin", "side"]):
        ts, ad, nt = g["ts"].to_numpy(), g["address"].to_numpy(), g["notional"].to_numpy()
        silent_until, lo = -1, 0
        for i in range(len(ts)):
            if ts[i] < silent_until:
                lo = i + 1
                continue
            while ts[lo] < ts[i] - win:
                lo += 1
            seg = slice(lo, i + 1)
            if len(set(ad[seg])) >= p["min_wallets"] and nt[seg].sum() >= p["min_notional"]:
                rows.append(dict(kind=kind, coin=coin, side=side, ts=int(ts[i]), wallets=len(set(ad[seg])), fills=i + 1 - lo,
                                 notional=float(nt[seg].sum()), mean_u=float(g["u"].to_numpy()[seg].mean())))
                silent_until = ts[i] + cool
                lo = i + 1
    return pd.DataFrame(rows).sort_values("ts").reset_index(drop=True) if rows else pd.DataFrame(columns=["kind", "coin", "side", "ts", "wallets", "fills", "notional", "mean_u"])

"""Commands: lock, verify, evaluate, report. See README.md."""
from __future__ import annotations
import argparse, hashlib, json, sys, time
from pathlib import Path
import numpy as np
import pandas as pd
from . import events as E, data as D, outcomes as O

ROOT = D.ROOT
RES = ROOT / "results"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def definition_hash() -> str:
    src = (Path(E.__file__)).read_bytes()
    return sha(src + json.dumps(E.PARAMS, sort_keys=True).encode())


def wallet_sets(fills: pd.DataFrame, tiers: dict) -> dict:
    early = fills[fills["ts"] < E.SPLIT_MS]
    net = (early["realized_pnl"] - early["fee"]).groupby(early["address"]).sum()
    return {
        "all": set(tiers),
        "verified": {a for a, t in tiers.items() if t == "verified"},
        "early_profitable": set(net[net > 0].index) & set(tiers),
    }


def make_events(c: pd.DataFrame, p: dict) -> pd.DataFrame:
    """Events with the short addresses of the wallets in each cluster."""
    ev = pd.concat([E.detect(c, "stop", p), E.detect(c, "take", p)], ignore_index=True)
    ev["period"] = np.where(ev["ts"] < E.SPLIT_MS, "early", "holdout")
    ev["time_utc"] = pd.to_datetime(ev["ts"], unit="ms", utc=True).dt.strftime("%Y-%m-%d %H:%M")
    return ev.sort_values(["ts", "coin"]).reset_index(drop=True)


def csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False, float_format="%.6g").encode()


def cmd_lock(a):
    fills = D.load_fills()
    c = E.closing_fills(fills)
    ev = make_events(c, E.PARAMS)
    early = ev[ev["period"] == "early"].drop(columns=["period"])
    RES.mkdir(exist_ok=True)
    (RES / "early_events.csv").write_bytes(csv_bytes(early))
    lock = dict(locked_utc=pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M:%S"), params=E.PARAMS, split_utc=E.SPLIT_UTC,
                definition_sha256=definition_hash(), early_events_sha256=sha(csv_bytes(early)), early_events=len(early),
                note="Computed before any forward return was evaluated. The holdout is evaluated only after this file is committed.")
    (RES / "locks.json").write_text(json.dumps(lock, indent=1))
    print(json.dumps(lock, indent=1))


def cmd_verify(a):
    lock = json.loads((RES / "locks.json").read_text())
    ok1 = definition_hash() == lock["definition_sha256"]
    ok2 = sha((RES / "early_events.csv").read_bytes()) == lock["early_events_sha256"]
    print("event definition hash", "matches" if ok1 else "DOES NOT MATCH")
    print("early event list hash", "matches" if ok2 else "DOES NOT MATCH")
    sys.exit(0 if ok1 and ok2 else 1)


def run_cell_set(P, ev_all, ev, pools_cache, rng, label):
    out = {}
    for kind in ("stop", "take"):
        for side in ("long", "short", "pooled"):
            sub = ev[(ev["kind"] == kind) & ((ev["side"] == side) if side != "pooled" else True)].reset_index(drop=True)
            if side == "pooled":
                pools = [pools_cache[(r.kind, r.coin, r.side, r.ts)] for r in sub.itertuples()]
            else:
                pools = [pools_cache[(r.kind, r.coin, r.side, r.ts)] for r in sub.itertuples()]
            for col in list(O.HORIZONS) + list(O.INTO):
                res = O.perm_test(P, sub, pools, col, rng) if len(sub) else dict(n=0)
                out[f"{kind}|{side}|{col}"] = res
    return out


def cmd_evaluate(a):
    t0 = time.time()
    lock = json.loads((RES / "locks.json").read_text())
    if definition_hash() != lock["definition_sha256"]:
        sys.exit("event definition changed since the lock; refusing to evaluate")
    fills = D.load_fills(); tiers = D.wallet_tiers(); P = D.Prices()
    sets = wallet_sets(fills, tiers)
    report = dict(generated_utc=pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M:%S"), cost_bps=O.COST_BPS, seed=O.SEED, n_perm=O.N_PERM, sets={})
    variants = [("main", "all", E.PARAMS), ("verified_only", "verified", E.PARAMS), ("early_profitable_wallets", "early_profitable", E.PARAMS),
                ("looser_threshold", "all", dict(E.PARAMS, underwater=0.005, min_wallets=2))]
    lo = max(E.SPLIT_MS // 60000, P.m0); hi = P.m1
    for name, ws, p in variants:
        rng = np.random.default_rng(O.SEED)
        c = E.closing_fills(fills[fills["address"].isin(sets[ws])])
        ev = make_events(c, p)
        evh = ev[ev["period"] == "holdout"].reset_index(drop=True)
        eve = ev[ev["period"] == "early"].reset_index(drop=True)
        evh = O.evaluate(P, evh); eve = O.evaluate(P, eve)
        pools_list = O.control_pools(P, evh, lo, hi, ev)
        cache = {(r.kind, r.coin, r.side, r.ts): pools_list[i] for i, r in enumerate(evh.itertuples())}
        cells = run_cell_set(P, ev, evh, cache, rng, name)
        pl = {k: v["p_raw"] for k, v in cells.items() if "p_raw" in v and k.split("|")[2] in O.HORIZONS}
        hp = O.holm(pl)
        for k, v in hp.items():
            cells[k]["p_holm"] = v
        early_summary = {}
        for kind in ("stop", "take"):
            for col in O.HORIZONS:
                x = eve[eve["kind"] == kind][col].dropna()
                early_summary[f"{kind}|{col}"] = dict(n=int(len(x)), mean_bps=float(x.mean()) if len(x) else None)
        dropped = int(sum(p_ is None for p_ in pools_list))
        report["sets"][name] = dict(wallets=len(sets[ws]), params=p, events=dict(early=len(eve), holdout=len(evh),
                                    holdout_stop=int((evh.kind == "stop").sum()), holdout_take=int((evh.kind == "take").sum()), no_control_pool=dropped),
                                    cells=cells, early=early_summary)
        evh.drop(columns=["minute"]).to_csv(RES / f"holdout_events_{name}.csv", index=False, float_format="%.6g")
        print(name, "events", len(eve), len(evh), f"{time.time()-t0:.0f}s", flush=True)
    report["runtime_s"] = round(time.time() - t0, 1)
    (RES / "blind_test.json").write_text(json.dumps(report, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="capclock")
    ap.add_argument("cmd", choices=["lock", "verify", "evaluate"])
    a = ap.parse_args(argv)
    {"lock": cmd_lock, "verify": cmd_verify, "evaluate": cmd_evaluate}[a.cmd](a)

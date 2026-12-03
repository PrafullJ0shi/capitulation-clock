"""Post-hoc check, written after the blind test was read. It changes no preregistered result.

The preregistered permutation test only resamples the controls, so it ignores how much the event outcomes
themselves vary, and many events land on the same day (one market move can create five events). This script
counts distinct UTC days and bootstraps whole days to get an interval that respects that clustering.
"""
import json
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(20261204)
out = {"note": "post-hoc, not preregistered", "cells": {}}
e = pd.read_csv(ROOT / "results/holdout_events_main.csv")
e["day"] = e["time_utc"].str[:10]
for kind in ("stop", "take"):
    for side in ("long", "short", "pooled"):
        s = e[(e.kind == kind) & ((e.side == side) if side != "pooled" else True)]
        for h in ("1h", "4h", "24h"):
            x = s.dropna(subset=[h])
            if len(x) < 3:
                continue
            days = x.groupby("day")[h].apply(list)
            ds = list(days.values)
            bs = []
            for _ in range(10000):
                pick = rng.integers(0, len(ds), len(ds))
                bs.append(np.mean(np.concatenate([ds[i] for i in pick])))
            out["cells"][f"{kind}|{side}|{h}"] = dict(events=int(len(x)), days=int(len(ds)), mean_bps=float(x[h].mean()),
                                                      day_ci95_bps=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
(ROOT / "results/posthoc.json").write_text(json.dumps(out, indent=1))
for k, v in out["cells"].items():
    if k.startswith("stop"):
        print(k, v)

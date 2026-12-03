"""Step 1: copy a subset of the Herd daily fill files into data/ (read-only on the source).

For each day it writes
  data/bars/<day>.parquet   one row per coin and minute: last price, traded notional (all wallets)
  data/fills/<day>.parquet  fills of the followed wallets only (wallet_profiles.json winners)
Reads in batches so memory stays small on a shared machine.
"""
import json, os
from pathlib import Path
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc

SRC = Path(os.environ.get("CAPCLOCK_HERD_DATA", "/workspace/herd-of-top-traders/data"))
OUT = Path(__file__).resolve().parents[1] / "data"
COLS = ["coin", "price", "size", "timestamp", "direction", "realized_pnl", "fee", "address", "is_liquidation", "start_position"]
NUM = ("price", "size", "realized_pnl", "fee", "start_position")


def main():
    prof = json.loads((SRC / "wallet_profiles.json").read_text())
    wal = pa.array(sorted({w["address"] for w in prof["wallets"]}))
    (OUT / "bars").mkdir(parents=True, exist_ok=True); (OUT / "fills").mkdir(exist_ok=True)
    for f in sorted((SRC / "hf").glob("fills_*.parquet")):
        day = f.stem[6:]
        if (OUT / "fills" / f"{day}.parquet").exists():
            continue
        bars, fills, n = [], [], 0
        for b in pq.ParquetFile(f).iter_batches(batch_size=400_000, columns=COLS):
            n += b.num_rows
            t = pa.Table.from_batches([b])
            for c in NUM:
                t = t.set_column(t.schema.get_field_index(c), c, pc.cast(t[c], pa.float64()))
            ts = pc.cast(pc.cast(t["timestamp"], pa.timestamp("ms")), pa.int64())
            t = t.append_column("ts", ts).drop_columns(["timestamp"])
            d = t.select(["coin", "price", "size", "ts"]).to_pandas()
            d["minute"] = d["ts"] // 60000
            d["notional"] = d["price"] * d["size"]
            bars.append(d.groupby(["coin", "minute"]).agg(px=("price", "last"), tmax=("ts", "max"), vol=("notional", "sum"), n=("price", "size")).reset_index())
            m = pc.is_in(t["address"], value_set=wal)
            fills.append(t.filter(m).to_pandas())
        bb = pd.concat(bars).sort_values(["coin", "minute", "tmax"]).groupby(["coin", "minute"]).agg(px=("px", "last"), vol=("vol", "sum"), n=("n", "sum")).reset_index()
        bb.to_parquet(OUT / "bars" / f"{day}.parquet", index=False)
        g = pd.concat(fills).sort_values("ts")
        g.to_parquet(OUT / "fills" / f"{day}.parquet", index=False)
        print(day, n, len(g), flush=True)


if __name__ == "__main__":
    main()

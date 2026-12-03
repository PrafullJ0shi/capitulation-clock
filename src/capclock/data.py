"""Load copied fills and minute prices from data/ (written by scripts/extract.py)."""
from __future__ import annotations
import json, os
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
HERD = Path(os.environ.get("CAPCLOCK_HERD_DATA", "/workspace/herd-of-top-traders/data"))
FILL_COLS = ["ts", "coin", "address", "direction", "realized_pnl", "fee", "price", "size", "is_liquidation"]


def short(a: str) -> str:
    return a[:6] + "…" + a[-4:]


def load_fills(data: Path = DATA) -> pd.DataFrame:
    fs = sorted((data / "fills").glob("*.parquet"))
    return pd.concat([pd.read_parquet(f, columns=FILL_COLS) for f in fs], ignore_index=True)


def wallet_tiers(path: Path = HERD / "wallet_profiles.json") -> dict:
    return {w["address"]: w["tier"] for w in json.loads(path.read_text())["wallets"]}


class Prices:
    """Minute price grid per coin: last trade of each minute, plus a mask of minutes that had a trade."""

    def __init__(self, data: Path = DATA):
        b = pd.concat([pd.read_parquet(f) for f in sorted((data / "bars").glob("*.parquet"))], ignore_index=True)
        self.m0, self.m1 = int(b["minute"].min()), int(b["minute"].max())
        n = self.m1 - self.m0 + 1
        self.px, self.traded = {}, {}
        for coin, g in b.groupby("coin"):
            a = np.full(n, np.nan)
            a[g["minute"].to_numpy() - self.m0] = g["px"].to_numpy()
            self.traded[coin] = ~np.isnan(a)
            self.px[coin] = pd.Series(a).ffill().to_numpy()
        self._vol = {}

    def at(self, coin: str, minute: int) -> float:
        i = minute - self.m0
        if coin not in self.px or i < 0 or i >= len(self.px[coin]):
            return float("nan")
        return float(self.px[coin][i])

    def vol60(self, coin: str) -> np.ndarray:
        """Trailing 60 minute standard deviation of one-minute log returns, ending at each minute."""
        if coin not in self._vol:
            r = np.diff(np.log(self.px[coin]), prepend=np.nan)
            self._vol[coin] = pd.Series(r).rolling(60, min_periods=45).std().to_numpy()
        return self._vol[coin]

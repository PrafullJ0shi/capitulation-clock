import numpy as np, pandas as pd
from capclock import events as E, outcomes as O


def fill(ts_min, addr, direction, px, pnl, size, coin="BTC"):
    return dict(ts=int(ts_min * 60000), coin=coin, address=addr, direction=direction, realized_pnl=pnl, fee=0.0, price=px, size=size, is_liquidation=False)


def test_entry_and_underwater():
    # long entered at 100, closed at 98: pnl = -2 * size
    f = pd.DataFrame([fill(0, "a", "Close Long", 98.0, -200.0, 100.0), fill(0, "b", "Close Short", 102.0, -200.0, 100.0)])
    c = E.closing_fills(dict_to_df(f))
    assert np.allclose(c["u"], [0.02, 2 / 100], atol=1e-9)
    assert list(c["side"]) == ["long", "short"]


def dict_to_df(f):
    return f.assign(size=f["size"].astype(float))


def test_cluster_needs_three_wallets_and_notional():
    rows = [fill(m, a, "Close Long", 98.0, -4000.0, 2000.0) for m, a in [(0, "a"), (5, "b"), (10, "c")]]  # 196k each
    c = E.closing_fills(pd.DataFrame(rows))
    ev = E.detect(c, "stop")
    assert len(ev) == 1 and ev.iloc[0]["wallets"] == 3 and ev.iloc[0]["ts"] == 10 * 60000
    two = E.detect(E.closing_fills(pd.DataFrame(rows[:2])), "stop")
    assert len(two) == 0


def test_window_and_cooldown():
    rows = [fill(m, a, "Close Long", 98.0, -4000.0, 2000.0) for m, a in [(0, "a"), (50, "b"), (100, "c")]]
    assert len(E.detect(E.closing_fills(pd.DataFrame(rows)), "stop")) == 0     # spread over 100 min
    rows = [fill(m, a, "Close Long", 98.0, -4000.0, 2000.0) for m, a in [(0, "a"), (1, "b"), (2, "c"), (20, "d"), (21, "e"), (22, "f")]]
    assert len(E.detect(E.closing_fills(pd.DataFrame(rows)), "stop")) == 1     # second burst inside the 60 min cooldown


def test_profit_take_is_mirror():
    rows = [fill(m, a, "Close Long", 102.0, 4000.0, 2000.0) for m, a in [(0, "a"), (1, "b"), (2, "c")]]
    c = E.closing_fills(pd.DataFrame(rows))
    assert len(E.detect(c, "stop")) == 0 and len(E.detect(c, "take")) == 1


def test_holm_and_sign():
    h = O.holm({"a": 0.01, "b": 0.04, "c": 0.5})
    assert h["a"] == 0.03 and h["b"] == 0.08 and h["c"] == 0.5
    assert list(O.sign(["long", "short"])) == [1.0, -1.0]


def test_lock_matches_committed():
    import json
    from capclock import cli
    lock = json.loads((cli.RES / "locks.json").read_text())
    assert cli.definition_hash() == lock["definition_sha256"]
    assert cli.sha((cli.RES / "early_events.csv").read_bytes()) == lock["early_events_sha256"]

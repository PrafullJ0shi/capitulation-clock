"""Fill README.md from README.tmpl.md using results/*.json. Numbers are never typed into the README by hand."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BT = json.loads((ROOT / "results/blind_test.json").read_text())
PH = json.loads((ROOT / "results/posthoc.json").read_text())["cells"]
LOCK = json.loads((ROOT / "results/locks.json").read_text())
M = BT["sets"]["main"]
COST = BT["cost_bps"]
SIDES = [("long", "long-side"), ("short", "short-side"), ("pooled", "both sides")]


def hand(name, w=320):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/{name}-accent-dark.png">'
            f'<img alt="handwritten note" src="docs/hand/{name}-accent-light.png" width="{w}"></picture>')


def cell_table(kind, cells=None):
    cells = cells or M["cells"]
    out = ["| Side | Hold | Events | Mean, bps | Matched random, bps | 95% interval, bps | Share positive | p raw | p Holm |", "|---|---|---|---|---|---|---|---|---|"]
    for s, lab in SIDES:
        for h in ("1h", "4h", "24h"):
            c = cells.get(f"{kind}|{s}|{h}", {})
            if "mean_bps" not in c:
                out.append(f"| {lab} | {h} | {c.get('n', 0)} | | | | | | |")
                continue
            lo, hi = c["ci95_bps"]
            out.append(f"| {lab} | {h} | {c['n']} | {c['mean_bps']:+.1f} | {c['control_mean_bps']:+.1f} | [{lo:+.0f}, {hi:+.0f}] | {c['hit_rate']*100:.0f}% | {c['p_raw']:.3f} | {c['p_holm']:.3f} |")
    return "\n".join(out)


def into_table():
    out = ["| Kind | Side | 1 h before: events, mean, matched random | 4 h before: events, mean, matched random |", "|---|---|---|---|"]
    for kind, kl in (("stop", "stop-out"), ("take", "profit-take")):
        for s, lab in SIDES[:2]:
            row = []
            for h in ("in1h", "in4h"):
                c = M["cells"][f"{kind}|{s}|{h}"]
                row.append(f"{c['n']}, {c['mean_bps']:+.0f}, {c['control_mean_bps']:+.0f}" if "mean_bps" in c else "too few")
            out.append(f"| {kl} | {lab} | {row[0]} | {row[1]} |")
    return "\n".join(out)


def sens_table():
    out = ["| Variant | Wallets | Holdout stop-out events | Pooled 4 h mean, bps (matched random) | p raw | p Holm |", "|---|---|---|---|---|---|"]
    names = {"main": "Main (frozen)", "verified_only": "Verified tier only", "early_profitable_wallets": "Wallets profitable in the early period", "looser_threshold": "0.5% underwater, 2 wallets"}
    for k, lab in names.items():
        s = BT["sets"][k]; c = s["cells"]["stop|pooled|4h"]
        if "mean_bps" in c:
            out.append(f"| {lab} | {s['wallets']} | {s['events']['holdout_stop']} | {c['mean_bps']:+.1f} ({c['control_mean_bps']:+.1f}), n={c['n']} | {c['p_raw']:.3f} | {c['p_holm']:.3f} |")
        else:
            out.append(f"| {lab} | {s['wallets']} | {s['events']['holdout_stop']} | too few | | |")
    return "\n".join(out)


def passing():
    rows = []
    for k, c in M["cells"].items():
        kind, side, h = k.split("|")
        if h in ("1h", "4h", "24h") and c.get("p_holm", 1) < 0.05 and abs(c["mean_bps"]) > COST:
            ph = PH[k]
            rows.append(f"| {kind}, {side}, {h} | {c['n']} | {ph['days']} | {c['mean_bps']:+.1f} | {c['control_mean_bps']:+.1f} | {c['p_holm']:.3f} | [{ph['day_ci95_bps'][0]:+.0f}, {ph['day_ci95_bps'][1]:+.0f}] |")
    head = ["| Cell | Events | Distinct days | Mean, bps | Matched random, bps | p Holm | Day-clustered 95% interval (post hoc), bps |", "|---|---|---|---|---|---|---|"]
    return "\n".join(head + rows), len(rows)


def main():
    t = (ROOT / "README.tmpl.md").read_text()
    c = M["cells"]["stop|pooled|4h"]
    ptab, npass = passing()
    e = M["events"]
    rep = {
        "PASS_TABLE": ptab, "N_PASS": str(npass), "STOP_TABLE": cell_table("stop"), "TAKE_TABLE": cell_table("take"),
        "INTO_TABLE": into_table(), "SENS_TABLE": sens_table(),
        "N_EARLY": str(e["early"]), "N_HOLD": str(e["holdout"]), "N_HOLD_STOP": str(e["holdout_stop"]), "N_HOLD_TAKE": str(e["holdout_take"]),
        "LOOSE_L": f"{BT['sets']['looser_threshold']['cells']['stop|long|1h']['mean_bps']:+.0f}", "LOOSE_S": f"{BT['sets']['looser_threshold']['cells']['stop|short|1h']['mean_bps']:+.0f}", "MAIN_N": str(c["n"]), "MAIN_DAYS": str(PH["stop|pooled|4h"]["days"]), "MAIN_MEAN": f"{c['mean_bps']:+.1f}", "MAIN_CTRL": f"{c['control_mean_bps']:+.1f}", "MAIN_NET": f"{c['mean_bps']-COST:+.1f}",
        "MAIN_LO": f"{c['ci95_bps'][0]:+.0f}", "MAIN_HI": f"{c['ci95_bps'][1]:+.0f}", "MAIN_P": f"{c['p_raw']:.2f}",
        "N_STOP_ALL": str(M["events"]["holdout_stop"]), "NO_POOL": str(e["no_control_pool"]), "COST": f"{COST:.0f}",
        "DEF_HASH": LOCK["definition_sha256"], "EARLY_HASH": LOCK["early_events_sha256"], "LOCKED": LOCK["locked_utc"], "RUNTIME": str(BT["runtime_s"]),
        "H_DEFS": hand("n01", 360), "H_THREE": hand("n02", 360), "H_OPP": hand("n03", 320), "H_MATCH": hand("n04", 360), "H_ONCE": hand("n05", 300),
        "H_FEES": hand("n06", 300), "H_CLUSTER": hand("n07", 360), "H_AFTER": hand("n08", 320), "H_NOEDGE": hand("n09", 360),
    }
    for k, v in rep.items():
        t = t.replace("{{" + k + "}}", v)
    assert "{{" not in t, "unfilled placeholder"
    (ROOT / "README.md").write_text(t)
    print("README written", len(t))


if __name__ == "__main__":
    main()

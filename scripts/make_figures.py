"""Build every figure from files in results/. No number is typed in by hand.

    python scripts/make_figures.py          # docs/fig/<name>-<theme>.svg
    python scripts/make_figures.py --png    # also PNGs (needs Playwright and Chromium)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgkit import ROOT, THEMES, text, hand, wrap, html_page  # noqa: E402

OUT = ROOT / "docs/fig"
BT = json.loads((ROOT / "results/blind_test.json").read_text())
MAIN = BT["sets"]["main"]
LOCK = json.loads((ROOT / "results/locks.json").read_text())
EV = pd.concat([pd.read_csv(ROOT / "results/early_events.csv"), pd.read_csv(ROOT / "results/holdout_events_main.csv")], ignore_index=True)


def banner(th, T):
    W, H = 1280, 300
    x0, x1, y1 = 760, 1232, 232
    t0, t1 = EV["ts"].min(), EV["ts"].max()
    split = (pd.Timestamp("2026-11-03", tz="UTC").value // 10**6)
    sx = lambda t: x0 + (x1 - x0) * (t - t0) / (t1 - t0)
    b = [f'<line x1="48" y1="64" x2="{W-48}" y2="64" stroke="{T["ink"]}" stroke-width="1"/>']
    b.append(text(48, 52, "RESEARCH NOTE  |  HYPERLIQUID PERPS  |  READ ONLY  |  PREREGISTERED", 11, "muted", "sans", 500, T=T))
    b.append(text(48, 150, "Capitulation Clock", 64, "ink", "serif", 600, T=T))
    b.append(text(48, 192, "When several good wallets give up on a losing position", 20, "ink", "serif", 400, italic=True, T=T))
    b.append(text(48, 220, "at the same time, what does price do next?", 20, "ink", "serif", 400, italic=True, T=T))
    holdout = MAIN["cells"]["stop|pooled|4h"]
    verdict = "no edge found" if not any(c.get("p_holm", 1) < 0.05 and c.get("mean_bps", 0) > 13 for k, c in MAIN["cells"].items() if k.split("|")[2] in ("1h", "4h", "24h") and k.startswith("stop|pooled")) else "see results"
    b.append(text(48, 268, f"Blind test on the main cell (stop-outs, 4 h): {verdict}.", 13, "accent", "sans", 500, T=T))
    b.append(f'<line x1="{x0}" y1="{y1}" x2="{x1}" y2="{y1}" stroke="{T["rule"]}" stroke-width="1"/>')
    for kind, yy, sz in (("stop", 150, 3.2), ("take", 190, 2.2)):
        for r in EV[EV["kind"] == kind].itertuples():
            col = T["accent"] if kind == "stop" else T["ink"]
            b.append(f'<circle cx="{sx(r.ts):.1f}" cy="{yy + (-8 if r.side == "long" else 8)}" r="{sz}" fill="{col}" fill-opacity="{0.9 if kind=="stop" else 0.55}"/>')
    b.append(f'<line x1="{sx(split):.1f}" y1="84" x2="{sx(split):.1f}" y2="{y1}" stroke="{T["ink"]}" stroke-width="1" stroke-dasharray="4,3"/>')
    b.append(text(sx(split) - 8, 100, "early: locked first", 11, "muted", "sans", anchor="end", T=T))
    b.append(text(sx(split) + 8, 100, "holdout: tested once", 11, "muted", "sans", T=T))
    b.append(text(x0 - 12, 154, "stop-out", 11, "accent", "sans", 500, anchor="end", T=T))
    b.append(text(x0 - 12, 194, "profit-take", 11, "muted", "sans", 500, anchor="end", T=T))
    b.append(text(x0, 252, "Every event, 19 Oct to 17 Nov 2026 UTC. Above the row: long-side. Below: short-side.", 11, "muted", "sans", T=T))
    return wrap("banner", "Capitulation Clock", "Banner with the project name and every event on a 30 day axis, split into early and holdout.", W, H, "".join(b), T)


def architecture(th, T):
    W, H = 1280, 320
    s = "arch"

    def node(x, y, w, h, name, sub, kind="plain"):
        stroke = T["accent"] if kind == "focal" else T["ink"]
        sw = 1.6 if kind == "focal" else 1
        dash = ' stroke-dasharray="4,3"' if kind == "ext" else ""
        o = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{T["paper"]}"/>'
        o += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="none" stroke="{stroke}" stroke-width="{sw}"{dash}/>'
        o += text(x + 12, y + 28, name, 14, "ink", "sans", 500, T=T)
        for k, l in enumerate(sub):
            o += text(x + 12, y + 48 + 16 * k, l, 11, "muted", "sans", T=T)
        return o

    def path(d, accent=False, dash=False):
        c = T["accent"] if accent else T["muted"]
        da = ' stroke-dasharray="5,4"' if dash else ""
        return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.3"{da} marker-end="url(#{s}-{"ac" if accent else "ar"})"/>'

    body = path("M208 116 H240") + path("M416 116 H448") + path("M624 116 H656", accent=True) + path("M832 116 H864") + path("M1040 116 H1072")
    body += path("M952 200 V152")
    body += f'<rect x="964" y="168" width="72" height="12" fill="{T["paper"]}"/>' + text(968, 178, "COMPARES", 10, "muted", "sans", 500, T=T)
    body += node(32, 80, 176, 72, "Herd fill files", ["30 daily parquet files", "read only"], "ext")
    body += node(240, 80, 176, 72, "Subset", ["977 followed wallets,", "minute price per coin"])
    body += node(448, 80, 176, 72, "Event detector", ["3 wallets, 30 min,", "100k USD, 1% underwater"])
    body += node(656, 80, 176, 72, "Hash lock", ["SHA-256 of definition", "and early event list"], "focal")
    body += node(864, 80, 176, 72, "Holdout test", ["3 Nov to 17 Nov,", "touched once"])
    body += node(1072, 80, 176, 72, "Results", ["tables, intervals,", "Holm adjusted p"])
    body += node(864, 200, 176, 72, "Matched controls", ["same coin, hour of day,", "volatility within 25%"], "ext")
    body += text(32, 224, "Committed in this order:", 11, "muted", "sans", T=T)
    body += text(32, 244, "1  PREREGISTRATION.md", 11, "ink", "sans", T=T)
    body += text(32, 262, "2  event code and hash lock", 11, "ink", "sans", T=T)
    body += text(32, 280, "3  holdout results", 11, "ink", "sans", T=T)
    return wrap("arch", "Capitulation Clock pipeline", "Six steps from the Herd fill files to the results tables, with the hash lock before the holdout test.", W, H, body, T)


def panel(b, T, th, rows, cols, title, x0, w, y0, lo, hi, note=None):
    """Dot and interval chart: event mean (dot) with its 95% interval, control mean (ring)."""
    sx = lambda v: x0 + w * (v - lo) / (hi - lo)
    rh = 40
    b.append(text(x0, y0 - 28, title, 13, "ink", "sans", 500, T=T))
    for v in range(int(np.ceil(lo / 200) * 200), int(hi) + 1, 200):
        b.append(f'<line x1="{sx(v):.1f}" y1="{y0 - 12}" x2="{sx(v):.1f}" y2="{y0 + rh * len(rows) - 8}" stroke="{T["rule"]}" stroke-width="{1.4 if v == 0 else 0.7}"/>')
        b.append(text(sx(v), y0 + rh * len(rows) + 8, f"{v:+d}" if v else "0", 11, "muted", "sans", anchor="middle", T=T))
    for i, (key, label, focal) in enumerate(rows):
        c = cols.get(key)
        y = y0 + rh * i + 10
        if not c or "mean_bps" not in c:
            b.append(text(sx(lo) + 6, y + 4, "too few events", 11, "muted", "sans", T=T))
            continue
        a, d = (max(c["ci95_bps"][0], lo), min(c["ci95_bps"][1], hi))
        col = T["accent"] if focal else T["ink"]
        b.append(f'<line x1="{sx(a):.1f}" y1="{y}" x2="{sx(d):.1f}" y2="{y}" stroke="{col}" stroke-width="1.4"/>')
        b.append(f'<circle cx="{sx(c["mean_bps"]):.1f}" cy="{y}" r="4.5" fill="{col}"/>')
        b.append(f'<circle cx="{sx(c["control_mean_bps"]):.1f}" cy="{y}" r="4.5" fill="{T["paper"]}" stroke="{T["muted"]}" stroke-width="1.4"/>')
        b.append(text(sx(hi) - 2, y - 8, f"n={c['n']}", 11, "muted", "sans", anchor="end", T=T))
    return b


def results(th, T):
    W, H = 1200, 460
    b = []
    b.append(text(32, 36, "Figure 2. Stop-out events, holdout: forward move after the event (basis points, signed)", 16, "ink", "serif", 600, T=T))
    rows = [("stop|long|{h}", "long-side", False), ("stop|short|{h}", "short-side", False), ("stop|pooled|{h}", "both sides", False)]
    x0s = [196, 508, 820]
    lo, hi = -400, 600
    for j, h in enumerate(("1h", "4h", "24h")):
        r2 = [(k.format(h=h), l, (k.startswith("stop|pooled") and h == "4h")) for k, l, _ in rows]
        panel(b, T, th, r2, MAIN["cells"], f"{h} after the event", x0s[j], 260, 120, lo, hi)
    for i, (_, l, _) in enumerate(rows):
        b.append(text(32, 120 + 40 * i + 14, l, 13, "ink", "sans", T=T))
    b.append(f'<line x1="32" y1="316" x2="1168" y2="316" stroke="{T["rule"]}"/>')
    b.append(text(32, 344, "Filled dot: mean of the events with its 95% bootstrap interval. Ring: mean of matched random times.", 11, "muted", "sans", T=T))
    b.append(text(32, 362, "Positive means price moved back in favour of the wallets that had just given up. Costs of 13 bps are not subtracted here.", 11, "muted", "sans", T=T))
    b.append(text(32, 380, "The accent marks the one preregistered main cell. Intervals cut at the axis ends.", 11, "muted", "sans", T=T))
    b.append(hand("n09", "accent", th, 800, 380, 340))
    return wrap("results", "Stop-out events: forward move", "Dot and interval chart of the mean signed move after stop-out events at 1, 4 and 24 hours against matched random times.", W, H, "".join(b), T)


def into(th, T):
    W, H = 1200, 420
    b = []
    b.append(text(32, 36, "Figure 3. The move into the event (basis points, signed, from before the event to the event)", 16, "ink", "serif", 600, T=T))
    rows = [("stop|long|{h}", "stop-out, long-side", True), ("stop|short|{h}", "stop-out, short-side", True), ("take|long|{h}", "profit-take, long-side", False), ("take|short|{h}", "profit-take, short-side", False)]
    x0s = [260, 700]
    lo, hi = -500, 350
    for j, h in enumerate(("in1h", "in4h")):
        r2 = [(k.format(h=h), l, f) for k, l, f in rows]
        panel(b, T, th, r2, MAIN["cells"], {"in1h": "1 h before", "in4h": "4 h before"}[h], x0s[j], 380 if j == 0 else 380, 120, lo, hi)
    for i, (_, l, _) in enumerate(rows):
        b.append(text(32, 120 + 40 * i + 14, l, 13, "ink", "sans", T=T))
    b.append(text(32, 340, "Negative for stop-outs means the wallets gave up after price had already moved against them. Ring: matched random times.", 11, "muted", "sans", T=T))
    b.append(hand("n08", "accent", th, 700, 312, 300))
    return wrap("into", "The move into the event", "Dot and interval chart of the signed move before stop-out and profit-take events against matched random times.", W, H, "".join(b), T)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for th, T in THEMES.items():
        for name, fn in [("banner", banner), ("architecture", architecture), ("results", results), ("into", into)]:
            p = OUT / f"{name}-{th}.svg"
            p.write_text(fn(th, T))
            made.append((p, th))
    if "--png" in sys.argv:
        from playwright.sync_api import sync_playwright
        import shutil
        shutil.copytree(ROOT / "docs/fonts", OUT / "fonts", dirs_exist_ok=True)
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            for p, th in made:
                h = OUT / (p.stem + ".tmp.html")
                h.write_text(html_page(p.read_text(), th))
                pg = br.new_page(device_scale_factor=2)
                pg.goto(h.as_uri()); pg.wait_for_timeout(500)
                pg.locator("svg").screenshot(path=str(p.with_suffix(".png")))
                pg.close(); h.unlink()
            br.close()
        shutil.rmtree(OUT / "fonts")
    print("made", len(made))


if __name__ == "__main__":
    main()

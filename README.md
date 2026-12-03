<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/fig/banner-dark.png">
    <img alt="Capitulation Clock: when several good wallets give up on a losing position at the same time, what does price do next?" src="docs/fig/banner-light.png" width="100%">
  </picture>
</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-A3123A"></a>
  <img alt="Python 3.10 or newer" src="https://img.shields.io/badge/python-3.10%2B-A3123A">
  <img alt="Read only, no orders" src="https://img.shields.io/badge/hyperliquid-read%20only-A3123A">
  <a href="PREREGISTRATION.md"><img alt="Preregistered blind test" src="https://img.shields.io/badge/blind%20test-preregistered-A3123A"></a>
  <img alt="Main cell: no edge found" src="https://img.shields.io/badge/main%20cell-no%20edge%20found-A3123A">
</p>

# Capitulation Clock

A research note, not a trading tool. It finds moments when at least three wallets from a list of good Hyperliquid traders close losing positions on the same coin inside 30 minutes, then asks what price did afterwards and whether that differs from random times. It places no orders and holds no keys.

## Result first

**The preregistered main cell shows no edge.** After a stop-out wave (both sides pooled, 4 hours later) the holdout mean was +7.9 bps over 22 events, against +15.9 bps for random times matched on coin, hour of day and volatility (95% interval [-89, +99], permutation p = 0.80). After the 13 bps round-trip cost that is -5.1 bps. The interval crosses zero.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n09-accent-dark.png"><img alt="handwritten note" src="docs/hand/n09-accent-light.png" width="360"></picture>

Two other cells out of 18 clear the frozen decision rule on paper. They are listed below with the reasons not to trust them. I do not call either an edge.

| Cell | Events | Distinct days | Mean, bps | Matched random, bps | p Holm | Day-clustered 95% interval (post hoc), bps |
|---|---|---|---|---|---|---|
| stop, short, 24h | 9 | 4 | +235.1 | -57.6 | 0.004 | [-442, +323] |
| take, short, 1h | 106 | 14 | +21.5 | -4.9 | 0.004 | [-14, +42] |

Events, days and the day-clustered interval count every event that has a return, including the few without a control pool, so the event counts differ a little from the test.

One more thing from the looser sensitivity set (0.5% underwater, 2 wallets): the first hour after a long-side stop-out has a signed mean of -33 bps and after a short-side stop-out +55 bps. Because the sign flips with the side, both mean the same thing in price terms: price fell. That looks like a downward drift in this holdout, not a reaction to the wallets, and it was not tested on new days.

What the numbers say about the wallets: they cut **after** price has moved against them (Figure 3), which is what a stop-out is. The move into the event is large and the move afterwards is not distinguishable from noise.

## Question and definition

> When several good wallets close losing positions on one coin within a short window, does price do something different afterwards from random times with the same hour of day and volatility?

The definition was fixed before any outcome was read ([PREREGISTRATION.md](PREREGISTRATION.md)).

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n01-accent-dark.png"><img alt="handwritten note" src="docs/hand/n01-accent-light.png" width="360"></picture>

| Parameter | Value |
|---|---|
| Followed wallets | 977 from Herd of Top Traders' list (328 verified, 649 probable) |
| Stop-out fill | closing fill (not a liquidation, at least 1,000 USD) whose exit is at least 1% beyond entry |
| Profit-take fill (mirror) | closing fill whose exit is at least 1% in profit |
| Event | at least 3 different wallets, at least 100,000 USD closed, inside a trailing 30 minutes, same coin and same side |
| Cooldown | 60 minutes per coin and side |
| Sides | long-side and short-side, always separate |
| Entry for returns | last price one minute after the event |
| Costs | 13 bps round trip |

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n02-accent-dark.png"><img alt="handwritten note" src="docs/hand/n02-accent-light.png" width="360"></picture>

The entry price of each closed position is recovered from the fill itself (price minus realised PnL per unit for a long). The event time is the time of the fill that completes the cluster, so nothing after it is used. The profit-take event is the mirror comparison: the same wallets and rules, on the winning side.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n03-accent-dark.png"><img alt="handwritten note" src="docs/hand/n03-accent-light.png" width="320"></picture>

## Blind test

![Pipeline: Herd fill files, subset, event detector, hash lock, holdout test, results, with matched controls feeding the test](docs/fig/architecture-light.png#gh-light-mode-only)
![Pipeline: Herd fill files, subset, event detector, hash lock, holdout test, results, with matched controls feeding the test](docs/fig/architecture-dark.png#gh-dark-mode-only)

*Figure 1. The order of work. The lock sits before the holdout test and the holdout test ran once.*

1. `PREREGISTRATION.md` was committed first.
2. The event definition and the early-period event list (107 events, 19 Oct to 2 Nov 2026 UTC) were hashed with SHA-256 and committed on 2026-12-03 19:24:18 UTC. `python -m capclock verify` recomputes both hashes.
   - definition: `3a6cf82ea82fa034cb37b44659d3c16330ae3cd7b0510beb8dee2ca04d91f1dd`
   - early event list: `eefdc3b25c400509b36211a5da1e495060e31f8920478558fa25181206f8a9cd`
3. Only then was the holdout (3 Nov to 17 Nov 2026 UTC) evaluated, once: 184 events, of which 30 stop-outs and 154 profit-takes.
4. Each event is compared with random times on the same coin, at the same UTC hour of day, more than 60 minutes from any event, with trailing one-hour volatility within 25% of the event's (50% if too few). The permutation test draws one control per event 10,000 times. 19 events had no usable control pool and are left out of the tests.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n04-accent-dark.png"><img alt="handwritten note" src="docs/hand/n04-accent-light.png" width="360"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n05-accent-dark.png"><img alt="handwritten note" src="docs/hand/n05-accent-light.png" width="300"></picture>

What was looked at before the lock: only event counts for a few candidate definitions, to avoid a definition with almost no events. No returns were looked at. The wallet list itself was built by Herd on the full 30 days, so it knows about the holdout. The sensitivity table below uses a wallet set built from the early period only.

## Results

All numbers are the holdout. "Mean" is the signed move after the event: positive means price moved back in favour of the wallets that had just closed (for a stop-out, a reversal). Basis points are gross. Subtract 13 bps for a trade.

![Mean signed move after stop-out events at 1, 4 and 24 hours with intervals, against matched random times](docs/fig/results-light.png#gh-light-mode-only)
![Mean signed move after stop-out events at 1, 4 and 24 hours with intervals, against matched random times](docs/fig/results-dark.png#gh-dark-mode-only)

*Figure 2. Stop-out events. Look at how far the dots sit from the rings and whether the line crosses the ring. Not shown: cost, and how many events fall on the same day.*

### Stop-out events

| Side | Hold | Events | Mean, bps | Matched random, bps | 95% interval, bps | Share positive | p raw | p Holm |
|---|---|---|---|---|---|---|---|---|
| long-side | 1h | 14 | -25.4 | +26.9 | [-141, +77] | 57% | 0.013 | 0.189 |
| long-side | 4h | 13 | -52.9 | +34.7 | [-184, +70] | 54% | 0.036 | 0.436 |
| long-side | 24h | 13 | -117.2 | +24.5 | [-318, +65] | 46% | 0.097 | 0.852 |
| short-side | 1h | 9 | +56.1 | +6.3 | [-30, +149] | 67% | 0.095 | 0.852 |
| short-side | 4h | 9 | +95.8 | -12.1 | [-15, +214] | 56% | 0.013 | 0.189 |
| short-side | 24h | 9 | +235.1 | -57.6 | [-50, +519] | 67% | 0.000 | 0.004 |
| both sides | 1h | 23 | +6.5 | +18.9 | [-72, +80] | 61% | 0.469 | 1.000 |
| both sides | 4h | 22 | +7.9 | +15.9 | [-89, +99] | 55% | 0.796 | 1.000 |
| both sides | 24h | 22 | +26.9 | -8.7 | [-152, +202] | 55% | 0.558 | 1.000 |

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n07-accent-dark.png"><img alt="handwritten note" src="docs/hand/n07-accent-light.png" width="360"></picture>

Many events share a day. On 4 Nov five short-side events on four coins fall inside about two hours, so the number of independent observations is the number of days, not events. The preregistered permutation test resamples only the controls and ignores that, which makes it too generous when there are few events. After reading the results I added a day-clustered bootstrap (`scripts/posthoc.py`, marked post hoc, nothing in the preregistered tables was changed by it).

### Profit-taking events (the mirror)

| Side | Hold | Events | Mean, bps | Matched random, bps | 95% interval, bps | Share positive | p raw | p Holm |
|---|---|---|---|---|---|---|---|---|
| long-side | 1h | 35 | +0.9 | +15.2 | [-51, +54] | 46% | 0.371 | 1.000 |
| long-side | 4h | 35 | -30.0 | -10.5 | [-90, +29] | 40% | 0.535 | 1.000 |
| long-side | 24h | 35 | -193.6 | -74.9 | [-319, -67] | 29% | 0.046 | 0.459 |
| short-side | 1h | 106 | +21.5 | -4.9 | [-7, +53] | 57% | 0.000 | 0.004 |
| short-side | 4h | 103 | +17.3 | +11.7 | [-26, +62] | 52% | 0.679 | 1.000 |
| short-side | 24h | 98 | +36.6 | +104.4 | [-38, +110] | 49% | 0.036 | 0.436 |
| both sides | 1h | 141 | +16.4 | +0.1 | [-8, +43] | 54% | 0.013 | 0.189 |
| both sides | 4h | 138 | +5.3 | +6.1 | [-31, +42] | 49% | 0.947 | 1.000 |
| both sides | 24h | 133 | -24.0 | +56.9 | [-90, +43] | 44% | 0.005 | 0.078 |

### The move into the event

![Mean signed move in the hour and four hours before the event](docs/fig/into-light.png#gh-light-mode-only)
![Mean signed move in the hour and four hours before the event](docs/fig/into-dark.png#gh-dark-mode-only)

*Figure 3. Before the event. Not tradable: this is only the path the wallets were on when they acted.*

| Kind | Side | 1 h before: events, mean, matched random | 4 h before: events, mean, matched random |
|---|---|---|---|
| stop-out | long-side | 14, -229, -3 | 14, -320, -23 |
| stop-out | short-side | 10, -209, +33 | 10, -258, +72 |
| profit-take | long-side | 35, +148, -8 | 35, +128, -35 |
| profit-take | short-side | 106, +97, -4 | 106, +204, +16 |

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n08-accent-dark.png"><img alt="handwritten note" src="docs/hand/n08-accent-light.png" width="320"></picture>

### Sensitivity checks

Frozen in advance, reported in full, not used to choose anything.

| Variant | Wallets | Holdout stop-out events | Pooled 4 h mean, bps (matched random) | p raw | p Holm |
|---|---|---|---|---|---|
| Main (frozen) | 977 | 30 | +7.9 (+15.9), n=22 | 0.796 | 1.000 |
| Verified tier only | 328 | 8 | +78.4 (+33.3), n=7 | 0.254 | 1.000 |
| Wallets profitable in the early period | 482 | 13 | +65.2 (-52.6), n=10 | 0.000 | 0.002 |
| 0.5% underwater, 2 wallets | 977 | 116 | -4.3 (-16.2), n=100 | 0.404 | 1.000 |

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/hand/n06-accent-dark.png"><img alt="handwritten note" src="docs/hand/n06-accent-light.png" width="300"></picture>

## Limits

- Few events. The main cell has 22 events on at most 11 days. Intervals are wide and a real small effect would not show.
- Events on different coins at the same moment are not independent (BTC, ETH and HYPE move together).
- Only fills of the followed wallets are seen. A wallet that cuts a position slowly over hours does not make an event by this definition.
- Funding and each trade's real fee tier are not modelled. The 13 bps cost is an assumption.
- The wallet list was chosen with knowledge of the holdout (see above). The early-period list is the fix and it is in the sensitivity table.
- 30 days of data from one market regime. Nothing here says what happens in another.

Nothing in this repository is trading advice and nothing in it claims a profit.

## Install

```bash
git clone https://github.com/PrafullJ0shi/capitulation-clock
cd capitulation-clock
python -m venv .venv && . .venv/bin/activate
pip install -e ".[test]"
```

## Quickstart

The committed results can be checked without any data:

```bash
python -m capclock verify     # recomputes both SHA-256 hashes against results/locks.json
pytest -q                     # 6 tests on synthetic fills
python scripts/build_readme.py
```

To rebuild everything you need Herd of Top Traders' fill files (about 22 GB, not in this repository):

```bash
export CAPCLOCK_HERD_DATA=/path/to/herd-of-top-traders/data
python scripts/extract.py     # copies a 140 MB subset into data/, read only on the source
python -m capclock lock       # writes results/early_events.csv and results/locks.json
python -m capclock verify
python -m capclock evaluate   # holdout test, about 11.1 seconds
python scripts/posthoc.py
python scripts/make_figures.py --png
```

`lock` and `evaluate` are separate on purpose. `evaluate` refuses to run if the event definition no longer matches the lock.

## Files

| Path | What it is |
|---|---|
| `PREREGISTRATION.md` | Parameters, controls and test, written first |
| `src/capclock/events.py` | The frozen event definition |
| `src/capclock/outcomes.py` | Forward returns, controls, permutation test, Holm |
| `results/locks.json`, `results/early_events.csv` | The hash lock and the early event list |
| `results/holdout_events_*.csv` | Every holdout event and its returns (no wallet addresses) |
| `results/blind_test.json`, `results/posthoc.json` | All test numbers |
| `docs/hand/` | Handwritten margin notes, rendered images only |
| `DESIGN.md` | The look: Tufte and technical-report rules, one accent colour |

Related: [Herd of Top Traders](https://github.com/PrafullJ0shi/herd-of-top-traders), [Ductus](https://github.com/PrafullJ0shi/ductus) (the handwriting in the margin notes).

## Licence

MIT. See [LICENSE](LICENSE).

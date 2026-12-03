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

**The preregistered main cell shows no edge.** After a stop-out wave (both sides pooled, 4 hours later) the holdout mean was {{MAIN_MEAN}} bps over {{MAIN_N}} events, against {{MAIN_CTRL}} bps for random times matched on coin, hour of day and volatility (95% interval [{{MAIN_LO}}, {{MAIN_HI}}], permutation p = {{MAIN_P}}). After the {{COST}} bps round-trip cost that is {{MAIN_NET}} bps. The interval crosses zero.

{{H_NOEDGE}}

Two other cells out of 18 clear the frozen decision rule on paper. They are listed below with the reasons not to trust them. I do not call either an edge.

{{PASS_TABLE}}

Events, days and the day-clustered interval count every event that has a return, including the few without a control pool, so the event counts differ a little from the test.

One more thing from the looser sensitivity set (0.5% underwater, 2 wallets): the first hour after a long-side stop-out has a signed mean of {{LOOSE_L}} bps and after a short-side stop-out {{LOOSE_S}} bps. Because the sign flips with the side, both mean the same thing in price terms: price fell. That looks like a downward drift in this holdout, not a reaction to the wallets, and it was not tested on new days.

What the numbers say about the wallets: they cut **after** price has moved against them (Figure 3), which is what a stop-out is. The move into the event is large and the move afterwards is not distinguishable from noise.

## Question and definition

> When several good wallets close losing positions on one coin within a short window, does price do something different afterwards from random times with the same hour of day and volatility?

The definition was fixed before any outcome was read ([PREREGISTRATION.md](PREREGISTRATION.md)).

{{H_DEFS}}

| Parameter | Value |
|---|---|
| Followed wallets | 977 from Herd of Top Traders' list (328 verified, 649 probable) |
| Stop-out fill | closing fill (not a liquidation, at least 1,000 USD) whose exit is at least 1% beyond entry |
| Profit-take fill (mirror) | closing fill whose exit is at least 1% in profit |
| Event | at least 3 different wallets, at least 100,000 USD closed, inside a trailing 30 minutes, same coin and same side |
| Cooldown | 60 minutes per coin and side |
| Sides | long-side and short-side, always separate |
| Entry for returns | last price one minute after the event |
| Costs | {{COST}} bps round trip |

{{H_THREE}}

The entry price of each closed position is recovered from the fill itself (price minus realised PnL per unit for a long). The event time is the time of the fill that completes the cluster, so nothing after it is used. The profit-take event is the mirror comparison: the same wallets and rules, on the winning side.

{{H_OPP}}

## Blind test

![Pipeline: Herd fill files, subset, event detector, hash lock, holdout test, results, with matched controls feeding the test](docs/fig/architecture-light.png#gh-light-mode-only)
![Pipeline: Herd fill files, subset, event detector, hash lock, holdout test, results, with matched controls feeding the test](docs/fig/architecture-dark.png#gh-dark-mode-only)

*Figure 1. The order of work. The lock sits before the holdout test and the holdout test ran once.*

1. `PREREGISTRATION.md` was committed first.
2. The event definition and the early-period event list ({{N_EARLY}} events, 19 Oct to 2 Nov 2026 UTC) were hashed with SHA-256 and committed on {{LOCKED}} UTC. `python -m capclock verify` recomputes both hashes.
   - definition: `{{DEF_HASH}}`
   - early event list: `{{EARLY_HASH}}`
3. Only then was the holdout (3 Nov to 17 Nov 2026 UTC) evaluated, once: {{N_HOLD}} events, of which {{N_HOLD_STOP}} stop-outs and {{N_HOLD_TAKE}} profit-takes.
4. Each event is compared with random times on the same coin, at the same UTC hour of day, more than 60 minutes from any event, with trailing one-hour volatility within 25% of the event's (50% if too few). The permutation test draws one control per event 10,000 times. {{NO_POOL}} events had no usable control pool and are left out of the tests.

{{H_MATCH}}

{{H_ONCE}}

What was looked at before the lock: only event counts for a few candidate definitions, to avoid a definition with almost no events. No returns were looked at. The wallet list itself was built by Herd on the full 30 days, so it knows about the holdout. The sensitivity table below uses a wallet set built from the early period only.

## Results

All numbers are the holdout. "Mean" is the signed move after the event: positive means price moved back in favour of the wallets that had just closed (for a stop-out, a reversal). Basis points are gross. Subtract {{COST}} bps for a trade.

![Mean signed move after stop-out events at 1, 4 and 24 hours with intervals, against matched random times](docs/fig/results-light.png#gh-light-mode-only)
![Mean signed move after stop-out events at 1, 4 and 24 hours with intervals, against matched random times](docs/fig/results-dark.png#gh-dark-mode-only)

*Figure 2. Stop-out events. Look at how far the dots sit from the rings and whether the line crosses the ring. Not shown: cost, and how many events fall on the same day.*

### Stop-out events

{{STOP_TABLE}}

{{H_CLUSTER}}

Many events share a day. On 4 Nov five short-side events on four coins fall inside about two hours, so the number of independent observations is the number of days, not events. The preregistered permutation test resamples only the controls and ignores that, which makes it too generous when there are few events. After reading the results I added a day-clustered bootstrap (`scripts/posthoc.py`, marked post hoc, nothing in the preregistered tables was changed by it).

### Profit-taking events (the mirror)

{{TAKE_TABLE}}

### The move into the event

![Mean signed move in the hour and four hours before the event](docs/fig/into-light.png#gh-light-mode-only)
![Mean signed move in the hour and four hours before the event](docs/fig/into-dark.png#gh-dark-mode-only)

*Figure 3. Before the event. Not tradable: this is only the path the wallets were on when they acted.*

{{INTO_TABLE}}

{{H_AFTER}}

### Sensitivity checks

Frozen in advance, reported in full, not used to choose anything.

{{SENS_TABLE}}

{{H_FEES}}

## Limits

- Few events. The main cell has {{MAIN_N}} events on at most {{MAIN_DAYS}} days. Intervals are wide and a real small effect would not show.
- Events on different coins at the same moment are not independent (BTC, ETH and HYPE move together).
- Only fills of the followed wallets are seen. A wallet that cuts a position slowly over hours does not make an event by this definition.
- Funding and each trade's real fee tier are not modelled. The {{COST}} bps cost is an assumption.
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
python -m capclock evaluate   # holdout test, about {{RUNTIME}} seconds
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

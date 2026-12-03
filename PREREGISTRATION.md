# Preregistration

Written and committed before any forward return, control draw or p-value was computed. The only thing looked at beforehand was the number of events each candidate definition produces (counts only, no prices), to pick a definition with enough events to test. That count check used the whole 30 days, so the holdout event count was known when the definition was frozen. Returns were not.

## Question

When several good wallets close losing positions on the same coin within a short window, what does price do afterwards, and is it different from random times with the same hour of day and volatility?

## Data

- Hyperliquid public daily fill files, 19 Oct 2026 to 17 Nov 2026 UTC (30 days), copied read-only from the Herd of Top Traders data folder.
- Followed wallets: the 977 wallets in Herd's `wallet_profiles.json` with tier `verified` (328) or `probable` (649). Their tier was assigned by Herd on the whole 30 days, so it looks ahead into the holdout. A second wallet set without that problem is run as a sensitivity check (below).
- Price series: the last traded price in each minute for each coin, taken from every fill by every wallet in the files.
- Early period (discovery, locked first): 19 Oct to 2 Nov 2026 UTC. Holdout (touched once): 3 Nov 2026 00:00 UTC to 17 Nov 2026 23:59 UTC.

## Event definition (frozen)

A closing fill is a fill with direction `Close Long` or `Close Short`, not a liquidation, at least 1,000 USD notional. The entry price is recovered from the fill (`entry = price - pnl/size` for a long, `price + pnl/size` for a short). Underwater `u` is the exit's distance past entry as a fraction of entry, positive when it is a loss.

| Parameter | Value |
|---|---|
| Stop-out fill | closing fill with `u >= 0.01` |
| Profit-take fill (mirror) | closing fill with `u <= -0.01` |
| Minimum different wallets | 3 |
| Minimum combined notional | 100,000 USD |
| Window | 30 minutes, trailing |
| Cooldown | 60 minutes per coin and side after an event, and the window restarts |
| Sides | long-side (closed positions were long) and short-side (closed positions were short), always separate |

The event time is the time of the fill that completes the cluster. Stop-out events are the main test. Profit-take events use the same parameters and are a comparison.

## Outcome definition (frozen)

- Entry price: the last traded price of the coin in the minute after the event minute (a one minute delay).
- Forward return at 1 h, 4 h and 24 h: price at entry plus h, over entry price, minus 1. A horizon is dropped for events whose end falls after the data.
- Direction sign `d`: +1 for long-side events, -1 for short-side events. The signed return is `s = d * forward return`. A positive `s` after a stop-out wave means the market moved back in favour of the people who just gave up (a reversal). A negative `s` means it kept going against them (continuation).
- Costs: 13 basis points round trip (4.5 bps taker fee and 2 bps slippage on each leg, rounded up). A reversal trade nets `s - 13 bps`. A continuation trade nets `-s - 13 bps`.
- Move into the event: the same `s` measured from 1 h and 4 h before the event minute to the event minute. This is not a tradable number. It says whether the wallets cut after a move.

## Controls (frozen)

For each holdout event, control times are minutes on the same coin, inside the holdout, with a trade in that minute, at the same UTC hour of day, more than 60 minutes from any event on that coin, and with a trailing 60 minute realised volatility (standard deviation of one minute returns) within 25% of the event's. If fewer than 5 such minutes exist the band widens to 50%, and if there are still fewer the event is dropped from the test and counted. A control gets the same `d`, entry rule and horizons as its event.

## Test (frozen)

- Permutation test: draw one control per event at random, take the mean of `s`, repeat 10,000 times (seed 20261204) to get the null distribution. The two-sided p-value is the share of draws at least as far from the null mean as the event mean. The same is done for the move into the event.
- Main cell: stop-out events, both sides pooled, 4 h horizon, reversal. Every other cell (side, horizon, profit-take) is reported but does not count as a finding on its own. The Holm family is the 18 cells (stop-out and profit-take, each long-side, short-side and pooled, at 1 h, 4 h and 24 h), and the Holm correction is applied and both raw and adjusted p-values are printed.
- Decision rule: an edge is claimed for a cell only if the Holm-adjusted p-value is below 0.05 and the mean net return after costs is above zero. Otherwise the report says no edge.
- Intervals: 95% bootstrap intervals of the mean (10,000 resamples) and the event counts are printed next to every number.

## Sensitivity checks (frozen, reported, not used to pick anything)

1. Verified tier only (328 wallets).
2. Wallets with positive realised PnL minus fees in the early period only (this removes the look-ahead in the tier).
3. Underwater threshold 0.5% and 2 wallets minimum.

## Hash lock

`results/locks.json` holds the SHA-256 of the event definition (`src/capclock/events.py` plus the parameter table) and of the early-period event list (`results/early_events.csv`), written and committed before the holdout evaluation is run. `python -m capclock verify` recomputes both hashes and checks them against the committed values.

## Known limits, stated now

- Few events. With 3 wallets, 30 minutes and 100,000 USD the holdout will have tens of events, not hundreds. Intervals will be wide.
- Events on different coins at the same time (for example BTC and ETH) are not independent.
- Fills of followed wallets are the only wallet data. A wallet that closes a position gradually over hours is not a stop-out wave by this definition.
- Funding payments and the exact fee tier of each trade are not modelled.

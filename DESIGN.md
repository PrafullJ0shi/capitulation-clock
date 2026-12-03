# Design

Capitulation Clock is a small research tool, so it should read like a short technical report: plain text first, figures second, one colour used with care. This file is written before any code and is the reference for the README, the figures and the handwritten notes.

## Direction

- **Report, not dashboard.** The README reads top to bottom like a lab note: question, method, numbers, caveats. No hero slogans, no feature grids, no marketing words.
- **Tufte rules.** High data to ink ratio. No chart borders, no 3D, no drop shadows, no gradients. Direct labels on the data instead of legends where possible. Small multiples (the same chart for each coin) instead of one crowded chart.
- **NASA report habits.** Numbered figures with a caption that says what to look at and what the figure does not show. Units on every axis. A "Limits" paragraph next to every result.
- **Honest by layout.** The blind-test result sits above the fold in the README, even when it is a negative one. Event counts are always printed next to every percentage.

## Colour

One accent on paper. Everything else is ink and grey.

| Token | Light | Dark | Job |
| --- | --- | --- | --- |
| `paper` | `#F6F2EA` | `#0E0D10` | Page and figure ground |
| `ink` | `#1B1A18` | `#EFEAE0` | Text, axes, data |
| `muted` | `#5D5A53` | `#A9A398` | Secondary text, grid |
| `rule` | `#D2CBBC` | `#3A3832` | Hairlines |
| `accent` | `#A3123A` | `#E2486E` | The one thing to look at: the capitulation event, the focal node, the holdout line |

It is the same palette as Herd of Top Traders, so the two repos look like one family. Long and short are never told apart by colour alone: figures also use the word, the sign and the side of the axis.

## Type

Two families, both open licence (SIL OFL).

| Role | Family | Use |
| --- | --- | --- |
| Reading and titles | Source Serif 4 | Titles 600, body and captions 400, italic for notes |
| Numbers and labels | IBM Plex Sans | Axis labels, tables, tick numbers, tabular figures |

Not used: Inter, Roboto, Space Grotesk, Geist. Code blocks use the system monospace and are the only place it appears.

Scale (px, figures use the same ratios): 11 axis ticks, 13 labels, 16 body, 20 section, 32 title. Spacing on a 4 px grid: 4, 8, 16, 24, 32, 48.

## Figures

- Every figure is a standalone SVG made by `scripts/make_figures.py` from files in `results/`. No number is typed into a figure by hand.
- Each figure ships in a light and a dark version, and the README switches between them with `<picture>`.
- The accent goes on one or two elements per figure. Nothing is filled with it except the single focal mark.
- Diagrams follow the diagram-design rules: at most nine nodes, right-angle connectors, labels on an opaque mask clear of the stroke, no shadows, the focal node in the accent.
- A figure that a sentence could replace is deleted.

## Handwriting

Margin notes, short chart annotations and captions that are meant to feel like a pencil note are rendered with Ductus in Prafull's hand. Only the finished images (`docs/hand/*.png`, transparent background, one light-ink and one dark-ink version) are committed. The private sample photos and the style profile that drive the writer stay on his machine and are never added to this repo. Every handwritten image is looked at word by word, and any word that does not read is drawn again.

## README rules

- One banner image at the top, light and dark versions.
- Three to five badges that mean something: licence, Python version, read-only, blind-test status, preregistered.
- Plain wording. No em dashes. No phrases like "unlock", "seamless" or "powerful".
- Install steps, a quickstart that really runs, and the real numbers from `results/`.

## Avoid

- More than one accent colour, neon, glass, glows or shadows.
- Emoji.
- Generic card layouts and vague taglines.
- Claims of an edge. If the test finds none, the README says so in the first screen.

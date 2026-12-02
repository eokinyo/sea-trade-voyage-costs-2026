# World sea trade has stalled, and the longer voyages are paid for most by the poorest importers: charts (2026)

Code and data for the two charts in the article "World sea trade has stalled, and the longer voyages are paid for most by the poorest importers".
The values are typed in from the UNCTAD press release of 26 November 2026 and the UNCTAD Review of Maritime Transport 2026 (see `input/`); nothing is downloaded or scraped. One script rebuilds both charts as PNG and SVG at website width (1600 x 950 px) and writes the plotted values as tidy CSVs to `output/`. Both charts carry the line "Source: UNCTAD; author's calculations".

| Chart | Input | Output |
|---|---|---|
| 1. Poorest importers face the sharpest consumer price rises: simulated rise in consumer prices by end of 2027, percent, under maritime fuel costs only and observed freight rate changes, for world, small island developing States (excluding Singapore) and least developed countries, with the fuel only real income effect in the note | `input/chart1_consumer_prices_2027.csv` | `output/chart1_consumer_prices_2027.png`, `.svg`, `.csv` |
| 2. Sea trade volumes stall while voyages grow longer: projected change in 2026, volumes (tons) versus distance (ton miles), percent, for all seaborne trade and five major energy cargoes | `input/chart2_trade_volumes_ton_miles_2026.csv` | `output/chart2_trade_volumes_ton_miles_2026.png`, `.svg`, `.csv` |

## Sources

| Source | Link | Release date | Retrieved |
|---|---|---|---|
| UNCTAD, "Global maritime trade set to stall in 2026 amid shipping disruptions and trade uncertainty", press release | https://unctad.org/press-material/global-maritime-trade-set-stall-2026-amid-shipping-disruptions-and-trade-uncertainty | 26 November 2026 | 2 December 2026 |
| UNCTAD, Review of Maritime Transport 2026 (full report PDF) | https://unctad.org/system/files/official-document/rmt2026_en.pdf | 26 November 2026 | 2 December 2026 |
| UNCTAD, Review of Maritime Transport 2026 (overview PDF) | https://unctad.org/system/files/official-document/rmt2026overview_en.pdf | 26 November 2026 | 2 December 2026 |
| UNCTAD, Review of Maritime Transport 2026 (publication page) | https://unctad.org/publication/review-maritime-transport-2026 | 26 November 2026 | 2 December 2026 |

Where each value comes from:

- Chart 1 (simulated consumer price rise by end of 2027 and fuel only real income effect): report Chapter III, section B.4 (pages 102 to 104; Figure III.12 on page 103 and text on page 104), and press release of 26 November 2026.
- Chart 2 (2026 projected change in tons and ton miles): report Chapter I, Table I.2 (page 9) and press release of 26 November 2026 for all seaborne trade (0.0% tons, 1.5% ton miles), and report Chapter I energy trade section (page 22) for crude oil, oil products, LPG, LNG and coal.

Local PDF SHA256 hashes verified on 2 December 2026:

- `rmt2026_en.pdf`: `d2da063161f8ec249502eff5111c27821513e7bbc0ffbeac1f2f5054359e9868`
- `rmt2026overview_en.pdf`: `cbef48135ab76b34437f5b9f73fe799e6e224ff1c5a38ee341cec402b83d3ebc`

## How to run

```bash
./run.sh
```

This creates a virtual environment, installs `requirements.txt`, rebuilds everything in `output/` and runs the tests.
By hand:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python make_charts.py
python -m pytest -q
```

The tests check that the input CSVs hold the values from the sources, that the plotted bar lengths equal the input CSVs, that negative values use a typographic minus sign, that the tidy CSVs match the inputs, that both images are 1600 x 950 px with the exact source line, and that a rebuild is byte identical.

## Licence

Code: MIT (see `LICENSE`). Data: UN Trade and Development (UNCTAD), Review of Maritime Transport 2026.

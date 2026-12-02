"""Rebuild both W50 charts and their tidy CSVs from the typed input CSVs.

Chart 1: simulated rise in consumer prices by end of 2027, percent (grouped
horizontal bars: maritime fuel costs only versus observed freight rate changes;
fuel only real income effect given in the note).
Chart 2: projected change in 2026, volumes (tons) versus distance (ton miles),
percent (grouped horizontal bars across all seaborne trade and five energy
cargoes).

Sources: UNCTAD press release of 26 November 2026 and UNCTAD, Review of
Maritime Transport 2026 (Chapter I Table I.2, Figure I.1 and energy trade
section; Chapter III section B.4, pages 102 to 104). Values are typed in (see
input/*.csv); nothing is downloaded or scraped.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "input"
OUTPUT = ROOT / "output"

CHART1_INPUT = INPUT / "chart1_consumer_prices_2027.csv"
CHART2_INPUT = INPUT / "chart2_trade_volumes_ton_miles_2026.csv"
CHART1_STEM = OUTPUT / "chart1_consumer_prices_2027"
CHART2_STEM = OUTPUT / "chart2_trade_volumes_ton_miles_2026"

WEBSITE_WIDTH_PX = 1600
WEBSITE_HEIGHT_PX = 950
DPI = 100
FIGSIZE = (WEBSITE_WIDTH_PX / DPI, WEBSITE_HEIGHT_PX / DPI)
CAPTION = "Source: UNCTAD; author's calculations"
SVG_HASHSALT = "sea-trade-voyage-costs-2026"
MINUS = "\u2212"

BLUE_COLOUR = "#2c5f8a"
RED_COLOUR = "#c0392b"


def read_input(path: Path) -> list[dict[str, str]]:
    """Read a typed input CSV, skipping the # comment lines that hold the source."""
    with open(path, encoding="utf-8", newline="") as f:
        lines = [line for line in f if not line.startswith("#")]
    return list(csv.DictReader(lines))


def fmt_pct(value: float, decimals: int = 2) -> str:
    """Format a percentage with a typographic minus sign for negative values."""
    if value < 0:
        return f"{MINUS}{abs(value):.{decimals}f}"
    return f"{value:.{decimals}f}"


def fmt_csv_pct(value: float, decimals: int = 2) -> str:
    """Format a percentage for CSV output using plain ASCII minus."""
    if abs(value) < 1e-12:
        value = 0.0
    return f"{value:.{decimals}f}"


def style() -> None:
    matplotlib.rcParams["svg.hashsalt"] = SVG_HASHSALT
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "font.size": 18,
        "axes.titlesize": 26,
        "axes.labelsize": 18,
        "xtick.labelsize": 16,
        "ytick.labelsize": 17,
        "legend.fontsize": 16,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.unicode_minus": True,
    })


def add_title(fig, title: str, subtitle: str) -> None:
    fig.text(0.04, 0.955, title, fontsize=26, fontweight="bold", ha="left", va="top")
    fig.text(0.04, 0.895, subtitle, fontsize=17, color="#444444", ha="left", va="top")


def add_caption(fig, note: str | None = None, note_y: float = 0.055) -> None:
    if note:
        fig.text(
            0.04, note_y, note,
            fontsize=13, color="#555555", ha="left", va="bottom",
            linespacing=1.35,
        )
    fig.text(0.04, 0.018, CAPTION, fontsize=14, color="#555555", ha="left", va="bottom")


def _set_svg_pixel_size(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    pattern = r'(<svg[^>]* width=")[^"]+(" height=")[^"]+"'
    repl = rf'\g<1>{WEBSITE_WIDTH_PX}px\g<2>{WEBSITE_HEIGHT_PX}px"'
    text, n = re.subn(pattern, repl, text, count=1)
    if n != 1:
        raise RuntimeError(f"could not set SVG pixel size on {path}")
    path.write_text(text, encoding="utf-8")


def save_chart(fig, stem: Path) -> None:
    """PNG and SVG at website width, with stable metadata so reruns are byte identical."""
    OUTPUT.mkdir(exist_ok=True)
    fig.savefig(stem.with_suffix(".png"), dpi=DPI, metadata={"Software": None})
    fig.savefig(stem.with_suffix(".svg"), metadata={"Date": None})
    _set_svg_pixel_size(stem.with_suffix(".svg"))


def write_tidy(rows: list[dict[str, object]], fields: list[str], path: Path) -> None:
    OUTPUT.mkdir(exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


CHART1_FIELDS = ["chart", "group", "scenario", "horizon", "measure", "percent"]
CHART2_FIELDS = ["chart", "cargo", "year", "metric", "percent"]


def chart1_tidy(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    out = []
    for r in rows:
        out.append({
            "chart": 1,
            "group": r["group"],
            "scenario": "Maritime fuel costs only",
            "horizon": "End of 2027",
            "measure": "Consumer prices",
            "percent": fmt_csv_pct(float(r["fuel_only_price_pct"]), 2),
        })
        out.append({
            "chart": 1,
            "group": r["group"],
            "scenario": "Observed freight rate changes",
            "horizon": "End of 2027",
            "measure": "Consumer prices",
            "percent": fmt_csv_pct(float(r["freight_rates_price_pct"]), 2),
        })
        out.append({
            "chart": 1,
            "group": r["group"],
            "scenario": "Maritime fuel costs only",
            "horizon": "End of 2027",
            "measure": "Real income (note)",
            "percent": fmt_csv_pct(float(r["fuel_only_real_income_pct"]), 2),
        })
    return out


def chart2_tidy(rows: list[dict[str, str]]) -> list[dict[str, object]]:
    out = []
    for r in rows:
        out.append({
            "chart": 2,
            "cargo": r["cargo"],
            "year": "2026",
            "metric": "Tons",
            "percent": fmt_csv_pct(float(r["tons_pct"]), 1),
        })
        out.append({
            "chart": 2,
            "cargo": r["cargo"],
            "year": "2026",
            "metric": "Ton miles",
            "percent": fmt_csv_pct(float(r["ton_miles_pct"]), 1),
        })
    return out


def build_chart1(rows: list[dict[str, str]]):
    style()
    # Highest price rise on top: barh draws index 0 at the bottom.
    ordered = sorted(rows, key=lambda r: float(r["freight_rates_price_pct"]))
    labels = [r["group"] for r in ordered]
    fuel_vals = [float(r["fuel_only_price_pct"]) for r in ordered]
    freight_vals = [float(r["freight_rates_price_pct"]) for r in ordered]

    y = list(range(len(ordered)))
    bar_h = 0.34
    offset = bar_h / 2 + 0.02

    fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
    fig.subplots_adjust(left=0.28, right=0.95, top=0.79, bottom=0.25)

    bars_freight = ax.barh(
        [i + offset for i in y], freight_vals, height=bar_h,
        color=RED_COLOUR, label="Observed freight rate changes", gid="freight_rates",
    )
    bars_fuel = ax.barh(
        [i - offset for i in y], fuel_vals, height=bar_h,
        color=BLUE_COLOUR, label="Maritime fuel costs only", gid="fuel_only",
    )

    for bar, v in zip(bars_freight, freight_vals):
        ax.text(
            v + 0.03, bar.get_y() + bar.get_height() / 2, fmt_pct(v, 2),
            va="center", ha="left", fontsize=17, fontweight="bold", color="#222222",
        )
    for bar, v in zip(bars_fuel, fuel_vals):
        ax.text(
            v + 0.03, bar.get_y() + bar.get_height() / 2, fmt_pct(v, 2),
            va="center", ha="left", fontsize=16, color="#222222",
        )

    ax.set_yticks(y, labels)
    ax.set_xlim(0, 1.90)
    ax.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8])
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: fmt_pct(x, 1)))
    ax.set_xlabel("Percent")
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_axisbelow(True)
    ax.legend(
        loc="upper left", bbox_to_anchor=(0.0, 1.11), ncol=2,
        frameon=False, handlelength=1.4, columnspacing=1.8,
    )

    by_group = {r["group"]: r for r in rows}
    w_inc = fmt_pct(float(by_group["World"]["fuel_only_real_income_pct"]), 2)
    sids_inc = fmt_pct(
        float(by_group["Small island developing States"]["fuel_only_real_income_pct"]), 2
    )
    ldc_inc = fmt_pct(
        float(by_group["Least developed countries"]["fuel_only_real_income_pct"]), 2
    )
    note = (
        "Note: Fuel only scenario assumes a sustained 70 to 80% rise in maritime fuel costs; "
        "freight rate scenario uses observed rate changes between January to February\n"
        "and March to June 2026; both assume the change lasts until around end of 2027. "
        "Small island developing States exclude Singapore. Real income effect of the\n"
        f"fuel only scenario: {w_inc}% world, {sids_inc}% small island developing States, "
        f"{ldc_inc}% least developed countries."
    )
    add_title(
        fig,
        "Poorest importers face the sharpest consumer price rises",
        "Simulated rise in consumer prices by end of 2027, percent",
    )
    add_caption(fig, note, note_y=0.052)
    return fig, ax


def build_chart2(rows: list[dict[str, str]]):
    style()
    # Keep the input table order top to bottom: barh draws index 0 at the bottom.
    ordered = list(reversed(rows))
    labels = [r["cargo"] for r in ordered]
    tons_vals = [float(r["tons_pct"]) for r in ordered]
    tm_vals = [float(r["ton_miles_pct"]) for r in ordered]

    y = list(range(len(ordered)))
    bar_h = 0.36
    offset = bar_h / 2 + 0.015

    fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
    fig.subplots_adjust(left=0.22, right=0.95, top=0.79, bottom=0.19)

    bars_tons = ax.barh(
        [i + offset for i in y], tons_vals, height=bar_h,
        color=BLUE_COLOUR, label="Volumes (tons)", gid="tons",
    )
    bars_tm = ax.barh(
        [i - offset for i in y], tm_vals, height=bar_h,
        color=RED_COLOUR, label="Distance (ton miles)", gid="ton_miles",
    )

    ax.axvline(0, color="#333333", linewidth=1.2, zorder=3)

    for bar, v in zip(bars_tons, tons_vals):
        cy = bar.get_y() + bar.get_height() / 2
        if v < 0:
            ax.text(v - 0.18, cy, fmt_pct(v, 1), va="center", ha="right",
                    fontsize=15, color="#222222")
        else:
            ax.text(v + 0.18, cy, fmt_pct(v, 1), va="center", ha="left",
                    fontsize=15, color="#222222")

    for bar, v in zip(bars_tm, tm_vals):
        cy = bar.get_y() + bar.get_height() / 2
        if v < 0:
            ax.text(v - 0.18, cy, fmt_pct(v, 1), va="center", ha="right",
                    fontsize=15, fontweight="bold", color="#222222")
        else:
            ax.text(v + 0.18, cy, fmt_pct(v, 1), va="center", ha="left",
                    fontsize=15, fontweight="bold", color="#222222")

    ax.set_yticks(y, labels)
    for tick in ax.get_yticklabels():
        if tick.get_text() == "All seaborne trade":
            tick.set_fontweight("bold")
    ax.set_xlim(-7.5, 9.2)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: fmt_pct(x, 0)))
    ax.set_xlabel("Percent")
    ax.grid(axis="x", color="#e5e5e5")
    ax.set_axisbelow(True)
    ax.legend(
        loc="upper left", bbox_to_anchor=(0.0, 1.11), ncol=2,
        frameon=False, handlelength=1.4, columnspacing=1.8,
    )

    note = (
        "Note: 2026 figures are UNCTAD projections and assume that the Strait of Hormuz "
        "conditions of the first half of the year broadly persist in the second half."
    )
    add_title(
        fig,
        "Sea trade volumes stall while voyages grow longer",
        "Projected change in 2026, volumes (tons) versus distance (ton miles), percent",
    )
    add_caption(fig, note, note_y=0.055)
    return fig, ax


def main() -> None:
    rows1 = read_input(CHART1_INPUT)
    rows2 = read_input(CHART2_INPUT)

    fig1, _ = build_chart1(rows1)
    save_chart(fig1, CHART1_STEM)
    plt.close(fig1)
    write_tidy(chart1_tidy(rows1), CHART1_FIELDS, CHART1_STEM.with_suffix(".csv"))

    fig2, _ = build_chart2(rows2)
    save_chart(fig2, CHART2_STEM)
    plt.close(fig2)
    write_tidy(chart2_tidy(rows2), CHART2_FIELDS, CHART2_STEM.with_suffix(".csv"))

    for stem in (CHART1_STEM, CHART2_STEM):
        for ext in (".png", ".svg", ".csv"):
            print(stem.with_suffix(ext).relative_to(ROOT))


if __name__ == "__main__":
    main()

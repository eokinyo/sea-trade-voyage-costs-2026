"""Done tests for team-ops #124.

1. Input CSVs match the #123 chart plan (typed from the UNCTAD sources).
2. Plotted bar values match the input CSVs; negative values use typographic minus.
3. Tidy CSVs match the input CSVs; PNG and SVG exist at website width (1600 x 950 px)
   with exact caption; rebuild is byte identical.
"""
from __future__ import annotations

import csv
import struct
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import make_charts as mc  # noqa: E402

# Chart plan on team-ops #123 / #124, chart 1 (UNCTAD RMT 2026 Ch. III B.4, pp. 102-104).
PLAN_CHART1 = [
    ("World", 0.19, 0.87, -0.20),
    ("Small island developing States", 0.27, 1.39, -0.33),
    ("Least developed countries", 0.35, 1.67, -0.30),
]

# Chart plan on team-ops #123 / #124, chart 2 (UNCTAD RMT 2026 Ch. I, Table I.2, Fig. I.1, p. 22).
PLAN_CHART2 = [
    ("All seaborne trade", 0.0, 1.5),
    ("Crude oil", -5.4, -4.6),
    ("Oil products", -5.9, -2.9),
    ("LPG", -5.2, 5.1),
    ("LNG", 1.4, 7.5),
    ("Coal", -1.0, 0.9),
]


@pytest.fixture(scope="module", autouse=True)
def built():
    mc.main()


def rows1():
    return mc.read_input(mc.CHART1_INPUT)


def rows2():
    return mc.read_input(mc.CHART2_INPUT)


def test_chart1_input_matches_plan():
    got = [
        (
            r["group"],
            float(r["fuel_only_price_pct"]),
            float(r["freight_rates_price_pct"]),
            float(r["fuel_only_real_income_pct"]),
        )
        for r in rows1()
    ]
    assert got == PLAN_CHART1


def test_chart2_input_matches_plan():
    got = [
        (r["cargo"], float(r["tons_pct"]), float(r["ton_miles_pct"]))
        for r in rows2()
    ]
    assert got == PLAN_CHART2


def _container_widths(container):
    return [round(p.get_width(), 6) for p in container]


def test_chart1_plotted_values_match_input():
    r = rows1()
    fig, ax = mc.build_chart1(r)
    labels = [t.get_text() for t in ax.get_yticklabels()]
    c_freight, c_fuel = ax.containers
    plotted_freight = dict(zip(labels, _container_widths(c_freight)))
    plotted_fuel = dict(zip(labels, _container_widths(c_fuel)))
    assert plotted_freight == {x["group"]: float(x["freight_rates_price_pct"]) for x in r}
    assert plotted_fuel == {x["group"]: float(x["fuel_only_price_pct"]) for x in r}
    note_texts = "\n".join(t.get_text() for t in fig.texts)
    assert f"{mc.MINUS}0.20% world" in note_texts
    assert f"{mc.MINUS}0.33% small island developing States" in note_texts
    assert f"{mc.MINUS}0.30% least developed countries" in note_texts
    mc.plt.close(fig)


def test_chart2_plotted_values_match_input_and_typographic_minus():
    r = rows2()
    fig, ax = mc.build_chart2(r)
    labels = [t.get_text() for t in ax.get_yticklabels()]
    c_tons, c_tm = ax.containers
    plotted_tons = dict(zip(labels, _container_widths(c_tons)))
    plotted_tm = dict(zip(labels, _container_widths(c_tm)))
    assert plotted_tons == {x["cargo"]: float(x["tons_pct"]) for x in r}
    assert plotted_tm == {x["cargo"]: float(x["ton_miles_pct"]) for x in r}
    bar_texts = [t.get_text() for t in ax.texts]
    for expected in (f"{mc.MINUS}5.4", f"{mc.MINUS}4.6", f"{mc.MINUS}5.9",
                     f"{mc.MINUS}2.9", f"{mc.MINUS}5.2", f"{mc.MINUS}1.0"):
        assert expected in bar_texts
    assert not any(t.startswith("-") for t in bar_texts)
    mc.plt.close(fig)


@pytest.mark.parametrize("stem,make_rows,tidy", [
    (mc.CHART1_STEM, rows1, mc.chart1_tidy),
    (mc.CHART2_STEM, rows2, mc.chart2_tidy),
])
def test_tidy_csv_matches_input(stem, make_rows, tidy):
    with open(stem.with_suffix(".csv"), encoding="utf-8", newline="") as f:
        got = list(csv.DictReader(f))
    expected = [{k: str(v) for k, v in row.items()} for row in tidy(make_rows())]
    assert got == expected


@pytest.mark.parametrize("stem", [mc.CHART1_STEM, mc.CHART2_STEM])
def test_png_and_svg_at_website_width_with_caption(stem):
    png = stem.with_suffix(".png").read_bytes()
    width, height = struct.unpack(">II", png[16:24])
    assert (width, height) == (mc.WEBSITE_WIDTH_PX, mc.WEBSITE_HEIGHT_PX)
    svg = stem.with_suffix(".svg").read_text(encoding="utf-8")
    assert f'width="{mc.WEBSITE_WIDTH_PX}px"' in svg
    assert mc.CAPTION == "Source: UNCTAD; author's calculations"
    assert mc.CAPTION in svg


def test_rebuild_is_byte_identical():
    before = {p.name: p.read_bytes() for p in mc.OUTPUT.iterdir()}
    mc.main()
    after = {p.name: p.read_bytes() for p in mc.OUTPUT.iterdir()}
    assert before == after

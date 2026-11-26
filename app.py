"""Houston Air Traffic Visual Analytics · Shiny for Python Application (DV 2026/2027).

Multi-tab visual analytics workspace where each analytical question (P1–P5) owns its
own focused visualization and local, task-specific controls (no global filters, no KPIs).
"""

from __future__ import annotations

from pathlib import Path
from shiny import App, ui

from src.data_loader import load_datasets
from src.modules.p1_periodicity import p1_server, p1_ui
from src.modules.placeholders import placeholder_server, placeholder_ui

WWW_DIR = Path(__file__).resolve().parent / "www"

# Preload compact Parquet tables once at startup
FLIGHTS_DF, AIRPORTS_DF = load_datasets()


app_ui = ui.page_navbar(
    ui.nav_panel(
        "P1 · Periodicity",
        p1_ui("p1"),
    ),
    ui.nav_panel(
        "P2 · Spatial Delays",
        placeholder_ui(
            "p2",
            question=(
                "Analyze geographic arrival delay patterns (ArrDelay) for Houston's network "
                "(IAH and HOU) and how they vary by origin airport."
            ),
            idiom="Proportional Symbol Map (colorblind-safe diverging scale centered at 0 min) with IAH vs. HOU Small Multiples and 33-Destination Difference Mode",
            interactions=[
                "Local Origin view selector: IAH, HOU, side-by-side Small Multiples, or common-route difference.",
                "Zoom and pan with quick CONUS vs. all U.S. toggle (including ANC, HNL, SJU).",
                "Metric switcher: Median ArrDelay, Mean ArrDelay, or % delayed > 15 min.",
                "Local airline and season filters with destination selection.",
            ],
        ),
    ),
    ui.nav_panel(
        "P3 · Flight Phases",
        placeholder_ui(
            "p3",
            question=(
                "How is total flight time distributed across its four phases "
                "(DepDelay, TaxiOut, AirTime, TaxiIn) across airlines?"
            ),
            idiom="Faceted Small Multiples of Violin/Box Plots (aligned by airline) with Parallel Coordinates profile and K-Means/Hierarchical airline clustering",
            interactions=[
                "Dynamic airline reordering by median or IQR of any of the 4 phases.",
                "Absolute minutes vs. % share of total elapsed time toggle.",
                "Outlier tail control (full range vs. P99 clip with explicit hidden-outlier note).",
                "Local distance range slider (controls route length effect on AirTime) and cluster K selector.",
            ],
        ),
    ),
    ui.nav_panel(
        "P4 · 24h Congestion",
        placeholder_ui(
            "p4",
            question=(
                "How do congestion and average flight delays evolve across the 24-hour cycle, "
                "and how do airlines differ?"
            ),
            idiom="Juxtaposed Aligned Time-Series (Focus+Context Multi-Line Delay Chart above synchronized Hourly Congestion Area/Bar Chart · no dual Y-axis)",
            interactions=[
                "Local Focus+Context airline selector (up to 6 categorical hues; rest muted gray).",
                "DepDelay vs. ArrDelay and Mean vs. Median (+ IQR band) toggles.",
                "Local weekday vs. weekend and origin filters, plus minimum hourly flight threshold (00h–04h guard).",
            ],
        ),
    ),
    ui.nav_panel(
        "P5 · Cancellations",
        placeholder_ui(
            "p5",
            question=(
                "What distribution of cancellation causes (A: Carrier, B: Weather, C: NAS, D: Security) "
                "does each airline exhibit?"
            ),
            idiom="Interactive Stacked Bar Chart with Dynamic Baseline Alignment (Change Alignment) supporting 100% normalized, absolute count, and rate per 1,000 flights",
            interactions=[
                "Dynamic cause baseline selector (aligns chosen cause, e.g. Carrier A, to x=0 per Weber's Law).",
                "Metric switcher: internal share (%), absolute count, or cancellation rate per 1,000 flights.",
                "Local season/month filter (winter weather vs. carrier causes) and dynamic airline sorting.",
            ],
        ),
    ),
    title="Data Visualization G9 · Houston Flights 2011",
    window_title="Data Visualization G9 · Houston Flights 2011",
    header=ui.tags.link(rel="stylesheet", href="styles.css?v=3"),
    fillable=False,
    id="main_nav",
)


def server(input, output, session):
    p1_server("p1", flights_df=FLIGHTS_DF)

    for mod_id in ("p2", "p3", "p4", "p5"):
        placeholder_server(mod_id, flights_df=FLIGHTS_DF)


app = App(app_ui, server, static_assets=WWW_DIR)

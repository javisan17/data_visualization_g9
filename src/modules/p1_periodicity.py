"""Idiom 1 (P1 · Periodicity): Matrix Heatmap (Month x Day of Week) of Daily Average Flights.

Theoretical grounding (Munzner VAD / DV 2026-2027):
- Data abstraction (What?): Multidimensional temporal table with two cyclic/ordered keys
  (Month and DayOfWeek) and a derived quantitative attribute (mean daily flights per cell).
- Task abstraction (Why?): Discover -> Browse/Explore -> Summarize/Compare over Trends and Features
  (weekly stability vs. seasonal changes in traffic intensity).
- Visual encoding and Interaction (How?):
  - 2D Matrix Heatmap using a perceptually uniform, colorblind-safe sequential palette (Blues).
  - Daily averages remove unequal weekday-count bias (4 vs. 5 occurrences per month).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from shiny import module, ui
from shinywidgets import output_widget, render_widget

from src.constants import (
    DAY_FULL_NAMES,
    DAY_NAMES,
    MONTH_FULL_NAMES,
    MONTH_NAMES,
)
from src.data_loader import build_calendar_skeleton


def _compute_daily_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate all 2011 Houston flights into a complete 365-day series."""
    cal = build_calendar_skeleton()
    counts = df.groupby("Date", as_index=False).size().rename(columns={"size": "flights"})
    daily = cal.merge(counts, on="Date", how="left")
    daily["flights"] = daily["flights"].fillna(0).astype(int)
    return daily


def _compute_matrix_tables(
    daily: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Build Month x DayOfWeek tables for daily mean, total flights, and day count."""
    months = list(range(1, 13))
    days = [1, 2, 3, 4, 5, 6, 7]

    agg = (
        daily.groupby(["Month", "DayOfWeek"], as_index=False)
        .agg(
            daily_mean=("flights", "mean"),
            total=("flights", "sum"),
            n_days=("flights", "count"),
        )
    )

    mean_df = agg.pivot(index="Month", columns="DayOfWeek", values="daily_mean").reindex(index=months, columns=days)
    total_df = agg.pivot(index="Month", columns="DayOfWeek", values="total").reindex(index=months, columns=days)
    ndays_df = agg.pivot(index="Month", columns="DayOfWeek", values="n_days").reindex(index=months, columns=days)
    return mean_df, total_df, ndays_df


def _build_matrix_figure(daily: pd.DataFrame, show_values: bool) -> go.Figure:
    """Build the clean Month x DayOfWeek Matrix Heatmap of daily average flights."""
    mean_df, total_df, ndays_df = _compute_matrix_tables(daily)
    months = mean_df.index.tolist()
    month_labels = [MONTH_NAMES[m] for m in months]
    day_labels = [DAY_NAMES[d] for d in [1, 2, 3, 4, 5, 6, 7]]

    z_arr = mean_df.to_numpy(dtype=float)
    z_clean: list[list[float | None]] = [
        [None if not np.isfinite(v) else float(v) for v in row] for row in z_arr
    ]

    custom = []
    text_matrix = []
    for i, m in enumerate(months):
        c_row = []
        t_row = []
        for j, d in enumerate([1, 2, 3, 4, 5, 6, 7]):
            dm = z_arr[i, j]
            tot = total_df.iloc[i, j]
            nd = ndays_df.iloc[i, j]
            c_row.append(
                [
                    MONTH_FULL_NAMES[m],
                    DAY_FULL_NAMES[d],
                    f"{dm:,.1f}" if np.isfinite(dm) else "N/A",
                    f"{int(tot):,}" if pd.notna(tot) else "0",
                    f"{int(nd)}" if pd.notna(nd) else "0",
                ]
            )
            t_row.append(f"{dm:.0f}" if (show_values and np.isfinite(dm)) else "")
        custom.append(c_row)
        text_matrix.append(t_row)

    fig = go.Figure(
        data=[
            go.Heatmap(
                z=z_clean,
                x=day_labels,
                y=month_labels,
                customdata=custom,
                text=text_matrix,
                texttemplate="%{text}" if show_values else None,
                textfont=dict(size=11),
                colorscale="Blues",
                xgap=2,
                ygap=2,
                hovertemplate=(
                    "<b>%{customdata[0]} · %{customdata[1]}</b><br>"
                    "Daily average: <b>%{customdata[2]}</b> flights/day<br>"
                    "Total flights: %{customdata[3]} (across %{customdata[4]} days)"
                    "<extra></extra>"
                ),
                colorbar=dict(
                    title=dict(text="Mean flights / day", side="right", font=dict(size=11)),
                    thickness=14,
                ),
            )
        ]
    )

    fig.update_yaxes(autorange="reversed", title="Month", showgrid=False, tickfont=dict(size=11))
    fig.update_xaxes(title="Day of week", showgrid=False, tickfont=dict(size=11))
    fig.update_layout(
        template="plotly_white",
        height=560,
        margin=dict(l=55, r=24, t=16, b=48),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(bgcolor="white", font_size=12),
    )
    return fig


@module.ui
def p1_ui() -> ui.TagChild:
    return ui.div(
        ui.tags.h2(
            "Does Houston air traffic follow a stable weekly pattern throughout the year, "
            "or does its intensity shift in specific months and seasons?",
            class_="dv-question",
        ),
        ui.div(
            ui.input_checkbox("show_values", "Show cell values", value=True),
            class_="dv-toolbar",
        ),
        ui.div(
            output_widget("main_heatmap"),
            class_="dv-plot",
        ),
        ui.tags.p(
            "Source: Houston commercial departures in 2011 (IAH and HOU · 227,496 flights across 365 days). "
            "Daily averages remove bias from months having 4 vs. 5 occurrences of a weekday.",
            class_="dv-footnote",
        ),
        class_="dv-page",
    )


@module.server
def p1_server(input, output, session, flights_df: pd.DataFrame):
    daily_all = _compute_daily_counts(flights_df)

    @render_widget
    def main_heatmap():
        return _build_matrix_figure(daily_all, show_values=bool(input.show_values()))

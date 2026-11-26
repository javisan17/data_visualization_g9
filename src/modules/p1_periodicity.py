"""Idiom 1 (P1 · Periodicity): Matrix Heatmap with 3-Level Semantic Temporal Zoom
(Seasons -> Months -> Weeks Daily Calendar).

Theoretical grounding (Munzner VAD / DV 2026-2027):
- Data abstraction (What?): Multidimensional temporal table with cyclic/ordered keys
  (Season / Month x DayOfWeek, and WeekIndex x DayOfWeek at daily resolution) and a derived
  quantitative attribute (mean daily flights, or exact daily flights at Weeks level).
- Task abstraction (Why?): Discover -> Browse/Explore -> Summarize/Compare over Trends and Features
  (weekly stability vs. seasonal changes in traffic intensity and holiday anomalies).
- Visual encoding and Interaction (How?):
  - 2D Matrix / Daily Calendar Heatmap using a perceptually uniform, colorblind-safe sequential
    palette (Blues).
  - Semantic temporal zoom (09-Manipulate view.pdf p. 23-24; 05-Tables.pdf p. 38): segmented
    granularity switch between Seasons (4 x 7), Months (12 x 7), and Weeks (horizontal 53 x 7
    daily calendar with optional U.S. holiday overlay).
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from shiny import module, render, ui
from shinywidgets import output_widget, render_widget

from src.constants import (
    DAY_FULL_NAMES,
    DAY_NAMES,
    MONTH_FULL_NAMES,
    MONTH_NAMES,
    MONTH_TO_SEASON,
    SEASON_ORDER,
    US_HOLIDAYS_2011,
)
from src.data_loader import build_calendar_skeleton


SEASON_ROW_LABELS: dict[str, str] = {
    "Winter": "Winter (Jan, Feb, Dec)",
    "Spring": "Spring (Mar, Apr, May)",
    "Summer": "Summer (Jun, Jul, Aug)",
    "Autumn": "Autumn (Sep, Oct, Nov)",
}


def _compute_daily_counts(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate all 2011 Houston flights into a complete 365-day series with Season and Holidays."""
    cal = build_calendar_skeleton()
    counts = df.groupby("Date", as_index=False).size().rename(columns={"size": "flights"})
    daily = cal.merge(counts, on="Date", how="left")
    daily["flights"] = daily["flights"].fillna(0).astype(int)
    daily["Season"] = daily["Month"].map(MONTH_TO_SEASON)
    daily["DateStr"] = daily["Date"].dt.strftime("%Y-%m-%d")
    daily["Holiday"] = daily["DateStr"].map(US_HOLIDAYS_2011).fillna("")
    return daily


def _build_aggregated_matrix(
    daily: pd.DataFrame,
    row_col: str,
    row_keys: list,
    row_labels: list[str],
    row_full_names: list[str],
    y_title: str,
    show_values: bool,
    height: int,
) -> go.Figure:
    """Build a Season x DayOfWeek or Month x DayOfWeek daily-average Matrix Heatmap."""
    days = [1, 2, 3, 4, 5, 6, 7]
    day_labels = [DAY_NAMES[d] for d in days]

    agg = (
        daily.groupby([row_col, "DayOfWeek"], as_index=False)
        .agg(
            daily_mean=("flights", "mean"),
            total=("flights", "sum"),
            n_days=("flights", "count"),
        )
    )

    mean_df = agg.pivot(index=row_col, columns="DayOfWeek", values="daily_mean").reindex(index=row_keys, columns=days)
    total_df = agg.pivot(index=row_col, columns="DayOfWeek", values="total").reindex(index=row_keys, columns=days)
    ndays_df = agg.pivot(index=row_col, columns="DayOfWeek", values="n_days").reindex(index=row_keys, columns=days)

    z_arr = mean_df.to_numpy(dtype=float)
    z_clean: list[list[float | None]] = [
        [None if not np.isfinite(v) else float(v) for v in row] for row in z_arr
    ]

    custom = []
    text_matrix = []
    for i, full_name in enumerate(row_full_names):
        c_row = []
        t_row = []
        for j, d in enumerate(days):
            dm = z_arr[i, j]
            tot = total_df.iloc[i, j]
            nd = ndays_df.iloc[i, j]
            c_row.append(
                [
                    full_name,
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
                y=row_labels,
                customdata=custom,
                text=text_matrix,
                texttemplate="%{text}" if show_values else None,
                textfont=dict(size=12 if len(row_keys) <= 4 else 11),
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

    left_margin = 148 if row_col == "Season" else 60
    fig.update_yaxes(autorange="reversed", title=y_title, showgrid=False, tickfont=dict(size=11))
    fig.update_xaxes(title="Day of week", showgrid=False, tickfont=dict(size=11))
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=left_margin, r=24, t=16, b=48),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(bgcolor="white", font_size=12),
    )
    return fig


def _build_daily_calendar_figure(
    daily: pd.DataFrame,
    show_holidays: bool,
) -> go.Figure:
    """Build horizontal 365-day Calendar Heatmap (53 weeks x 7 days) with optional U.S. holidays."""
    weeks = list(range(int(daily["WeekIndex"].min()), int(daily["WeekIndex"].max()) + 1))
    days = [1, 2, 3, 4, 5, 6, 7]
    day_labels = [DAY_NAMES[d] for d in days]
    month_means = daily.groupby("Month")["flights"].mean().to_dict()

    # Strictly Python None (never np.nan) for empty calendar corner cells (shinywidgets allow_nan=False)
    z_grid: list[list[float | None]] = [[None for _ in weeks] for _ in days]
    custom: list[list[list[str]]] = [[["", "", "", "", ""] for _ in weeks] for _ in days]

    w_to_idx = {w: idx for idx, w in enumerate(weeks)}
    for row in daily.itertuples(index=False):
        r_idx = int(row.DayOfWeek) - 1
        c_idx = w_to_idx[int(row.WeekIndex)]
        fl = int(row.flights)
        z_grid[r_idx][c_idx] = float(fl)
        hol_note = f"<br>Holiday: <b>{row.Holiday}</b>" if row.Holiday else ""
        custom[r_idx][c_idx] = [
            row.DateStr,
            DAY_FULL_NAMES[int(row.DayOfWeek)],
            f"{fl:,}",
            f"{float(month_means[int(row.Month)]):,.1f}",
            hol_note,
        ]

    # Month ticks and subtle boundary separators along the horizontal week axis
    month_ticks_pos = []
    month_ticks_lab = []
    month_boundaries = []
    for m in range(1, 13):
        m_weeks = daily.loc[daily["Month"] == m, "WeekIndex"]
        month_ticks_pos.append(float(m_weeks.mean()))
        month_ticks_lab.append(MONTH_NAMES[m])
        first_w = int(m_weeks.min())
        if first_w > weeks[0]:
            month_boundaries.append(first_w - 0.5)

    fig = go.Figure(
        data=[
            go.Heatmap(
                z=z_grid,
                x=weeks,
                y=day_labels,
                customdata=custom,
                colorscale="Blues",
                xgap=2,
                ygap=2,
                hovertemplate=(
                    "<b>%{customdata[1]} · %{customdata[0]}</b><br>"
                    "Daily flights: <b>%{customdata[2]}</b> (month avg: %{customdata[3]})"
                    "%{customdata[4]}"
                    "<extra></extra>"
                ),
                colorbar=dict(
                    title=dict(text="Flights / day", side="right", font=dict(size=11)),
                    thickness=14,
                ),
            )
        ]
    )

    if show_holidays:
        hols = daily[daily["Holiday"] != ""]
        if len(hols) > 0:
            fig.add_trace(
                go.Scatter(
                    x=[int(w) for w in hols["WeekIndex"]],
                    y=[DAY_NAMES[int(d)] for d in hols["DayOfWeek"]],
                    mode="markers",
                    marker=dict(
                        symbol="diamond-open",
                        size=9,
                        color="#1a1a1a",
                        line=dict(width=1.8, color="#1a1a1a"),
                    ),
                    customdata=[
                        [h, ds, int(fl)]
                        for h, ds, fl in zip(hols["Holiday"], hols["DateStr"], hols["flights"])
                    ],
                    hovertemplate=(
                        "<b>%{customdata[0]}</b> (%{customdata[1]})<br>"
                        "Flights: <b>%{customdata[2]:,}</b><extra></extra>"
                    ),
                    name="U.S. holidays",
                    showlegend=False,
                )
            )

    for b in month_boundaries:
        fig.add_shape(
            type="line",
            x0=b,
            x1=b,
            y0=-0.5,
            y1=6.5,
            line=dict(color="rgba(26,26,26,0.22)", width=1, dash="dot"),
        )

    fig.update_yaxes(autorange="reversed", title="Day of week", showgrid=False, tickfont=dict(size=11))
    fig.update_xaxes(
        tickmode="array",
        tickvals=month_ticks_pos,
        ticktext=month_ticks_lab,
        title="2011 calendar weeks (grouped by month)",
        showgrid=False,
        tickfont=dict(size=11),
    )
    fig.update_layout(
        template="plotly_white",
        height=390,
        margin=dict(l=60, r=24, t=16, b=52),
        plot_bgcolor="white",
        paper_bgcolor="white",
        hoverlabel=dict(bgcolor="white", font_size=12),
    )
    return fig


def _build_p1_figure(
    daily: pd.DataFrame,
    zoom_level: str,
    show_values: bool,
    show_holidays: bool,
) -> go.Figure:
    """Dispatch the active semantic zoom level."""
    if zoom_level == "seasons":
        return _build_aggregated_matrix(
            daily=daily,
            row_col="Season",
            row_keys=SEASON_ORDER,
            row_labels=[SEASON_ROW_LABELS[s] for s in SEASON_ORDER],
            row_full_names=[SEASON_ROW_LABELS[s] for s in SEASON_ORDER],
            y_title="Season",
            show_values=show_values,
            height=380,
        )

    if zoom_level == "months":
        m_keys = list(range(1, 13))
        return _build_aggregated_matrix(
            daily=daily,
            row_col="Month",
            row_keys=m_keys,
            row_labels=[MONTH_NAMES[m] for m in m_keys],
            row_full_names=[MONTH_FULL_NAMES[m] for m in m_keys],
            y_title="Month",
            show_values=show_values,
            height=540,
        )

    return _build_daily_calendar_figure(daily, show_holidays=show_holidays)


@module.ui
def p1_ui() -> ui.TagChild:
    z_id = module.resolve_id("zoom_level")
    return ui.div(
        ui.tags.h2(
            "Does Houston air traffic follow a stable weekly pattern throughout the year, "
            "or does its intensity shift in specific months and seasons?",
            class_="dv-question",
        ),
        ui.div(
            ui.div(
                ui.input_radio_buttons(
                    "zoom_level",
                    None,
                    choices={
                        "seasons": "Seasons",
                        "months": "Months",
                        "weeks": "Weeks",
                    },
                    selected="seasons",
                    inline=True,
                ),
                class_="dv-segmented dv-segmented-standalone",
            ),
            ui.div(
                ui.panel_conditional(
                    f"input['{z_id}'] !== 'weeks'",
                    ui.input_checkbox("show_values", "Show values", value=True),
                ),
                ui.panel_conditional(
                    f"input['{z_id}'] === 'weeks'",
                    ui.input_checkbox("show_holidays", "U.S. holidays", value=True),
                ),
                class_="dv-toolbar-group",
            ),
            class_="dv-toolbar",
        ),
        ui.div(
            output_widget("main_heatmap"),
            class_="dv-plot",
        ),
        ui.output_ui("footnote"),
        class_="dv-page",
    )


@module.server
def p1_server(input, output, session, flights_df: pd.DataFrame):
    daily_all = _compute_daily_counts(flights_df)

    @render_widget
    def main_heatmap():
        return _build_p1_figure(
            daily=daily_all,
            zoom_level=input.zoom_level(),
            show_values=bool(input.show_values()),
            show_holidays=bool(input.show_holidays()),
        )

    @render.ui
    def footnote():
        if input.zoom_level() == "weeks":
            return ui.tags.p(
                "Daily calendar view of all 365 days in 2011 (IAH and HOU · 227,496 flights). "
                "Open diamonds mark major U.S. federal holidays.",
                class_="dv-footnote",
            )
        return ui.tags.p(
            "Source: Houston commercial departures in 2011 (IAH and HOU · 227,496 flights across 365 days). "
            "Daily averages remove bias from periods having 4 vs. 5 occurrences of a weekday.",
            class_="dv-footnote",
        )

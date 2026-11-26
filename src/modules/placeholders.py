"""Plain typographic placeholders for upcoming idioms (P2–P5)."""

from __future__ import annotations

import pandas as pd
from shiny import module, render, ui


@module.ui
def placeholder_ui(
    question: str,
    idiom: str,
    interactions: list[str],
) -> ui.TagChild:
    return ui.div(
        ui.tags.h2(question, class_="dv-question"),
        ui.tags.dl(
            ui.tags.dt("Planned idiom"),
            ui.tags.dd(idiom),
            ui.tags.dt("Planned local controls and interactions"),
            ui.tags.dd(ui.tags.ul(*[ui.tags.li(item) for item in interactions])),
            ui.tags.dt("Dataset ready"),
            ui.tags.dd(ui.output_text("dataset_scope")),
            class_="dv-spec",
        ),
        class_="dv-page",
    )


@module.server
def placeholder_server(input, output, session, flights_df: pd.DataFrame):
    @render.text
    def dataset_scope():
        return (
            f"{len(flights_df):,} flights · {flights_df['UniqueCarrier'].nunique()} carriers · "
            f"{flights_df['Dest'].nunique()} destinations"
        )

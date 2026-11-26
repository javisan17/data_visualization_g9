# Houston Flights · Interactive Visual Analytics (DV 2026/2027)

Interactive Shiny for Python + Plotly visual analytics tool analyzing 227,496 commercial flights departing from Houston (`IAH` and `HOU`) in 2011.

## Local Setup and Execution (`uv`)

```bash
cd proyecto
uv sync
uv run python -m src.prepare_data   # reads data/raw/*.csv and writes Parquet files to data/curated/
uv run shiny run app.py --reload
```

Then open the local URL printed by Shiny (typically `http://127.0.0.1:8000`).

## Deployment (Posit Connect Cloud / Shinyapps.io)

- Python version is pinned to `3.12` (`.python-version`).
- `requirements.txt` is exported from `uv.lock` (`uv export --no-dev --no-hashes -o requirements.txt`).
- Raw CSV datasets live in `proyecto/data/raw/` and preprocessed `.parquet` files live in `proyecto/data/curated/` (only `data/curated/` is required at runtime).

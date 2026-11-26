# Data Visualization G9 · Houston Flights (2011)

Interactive Shiny for Python and Plotly visual analytics tool analyzing 227,496 commercial flights departing from Houston (`IAH` and `HOU`) in 2011.

## Prerequisites

Install **`uv`** (Python package and environment manager): https://docs.astral.sh/uv/getting-started/installation/

## Reproducible Local Setup

```bash
git clone https://github.com/javisan17/data_visualization_g9.git
cd data_visualization_g9
uv sync
uv run shiny run app.py --reload
```

Open the local URL printed by Shiny (typically `http://127.0.0.1:8000`).

### Team Workflow

- **Regenerate curated Parquet data** (only needed if `data/raw/*.csv` or `src/prepare_data.py` changes):
  ```bash
  uv run python -m src.prepare_data
  ```
- **Add a new package** and keep cloud deployment in sync:
  ```bash
  uv add <package>
  uv export --no-dev --no-hashes -o requirements.txt
  ```

## Deployment (Posit Connect Cloud / Shinyapps.io)

- Target Python runtime: `3.12` (`pyproject.toml` and `requirements.txt`).
- Raw CSVs live in `data/raw/` and preprocessed Parquet tables live in `data/curated/` (only `data/curated/` is required at runtime).

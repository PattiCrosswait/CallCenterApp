# Call Center App

Raphael’s independent bake-off build. A Streamlit dashboard for reviewing call center performance and choosing coaching priorities. The sample contains 20 fictional agents across North, Central and South teams for October 5–November 29, 2026.

## Run the dashboard

Use Python 3.13 and uv. From this folder:

```sh
uv venv .venv --python 3.13
uv pip install --python .venv/bin/python -r requirements-dev.txt
./run.sh
```

Open http://127.0.0.1:8501. The environment on Raphael’s machine is already installed. On Windows use `.venv\Scripts\python` in place of `.venv/bin/python`, then run `.venv\Scripts\python -m streamlit run app.py`.

## Use the app

1. Choose teams and a date range in the sidebar. On a narrow window, expand the sidebar using the top-left button.
2. Open Summary for metric highlights and agents ranked by coaching urgency. Red means immediate coaching and yellow means routine coaching. Expand Urgency thresholds to see the fictional settings.
3. Review the five summary metrics and choose a weekly trend in Team overview.
4. Sort the agent comparison table by clicking a column heading.
5. Open Agent workspace and select an agent. Review their metrics, trend, evidence counts and coaching priorities.
6. Use Reset filters to restore all teams and dates.

All calculations and advice follow the active filters. Survey and quality sample sizes appear in agent details and chart tables. Charts have a table of weekly values. Blank denominators show N/A. The sample targets are quality ≥90, resolution ≥80%, satisfaction ≥85%, and handling time ≤8 minutes. Efficiency advice requires adequate quality and resolution. Agents with incomplete evidence receive an insufficient-data message for the affected measures.

## Shared sample data

Use Download shared dataset in the sidebar to obtain the exact CSVs, manifest and data guide for both builds. The manifest contains SHA-256 checksums. The shared ZIP includes only the dataset and its description. Recreate the data using `python scripts/generate_data.py` with the committed seed.

## Verification

```sh
.venv/bin/python -m pytest -q
```

The tests cover contract AT01–AT10 including weighted aggregation, thresholds, invalid rows, reproducibility, team changes, empty selections and weekend data. Streamlit AppTest exercises the real app entrypoint. Automated checks support partner cross-testing and the separate human usability/scoring session.

## Project structure

- `app.py` contains layout, charts and interaction.
- `call_center/data.py` validates and filters CSV records.
- `call_center/metrics.py` computes weighted aggregates and weekly results.
- `call_center/coaching.py` contains the deterministic coaching rules.
- `data/` contains the fixed sample files and manifest.
- `tests/` contains calculation, coaching, validation and UI checks.
- `specs/001-call-center-dashboard/` contains the feature spec, implementation plan and completed tasks.

This build is developed locally on `raphael/dashboard`. The bake-off agreement calls for independent implementation until comparison. Branches in the same GitHub repository are visible to collaborators, so private implementation requires a local checkout or a separate private repository. Hosting and sharing this build can be configured when the intended audience is decided. Layout iteration can take place in `app.py` while retaining the tested calculations and coaching rules.

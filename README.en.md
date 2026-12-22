# DeliveryPulse

[Русский](README.md) · **English**

![Executive overview — Python/Matplotlib, synthetic data](docs/assets/portfolio/01-executive-dashboard.png)

![Six pre-specified hypotheses](docs/assets/portfolio/06-hypothesis-testing.png)

The verified demo covers **50,000 orders, 270 data quality checks, five marts and six hypotheses**. GitHub Actions also verified PostgreSQL and a query through Metabase. Python and Matplotlib generated the figures. [Gallery and provenance](docs/portfolio_demo.md).

DeliveryPulse examines late deliveries and profitability at a fictional logistics company. The workflow takes synthetic data from generation and validation through SQL marts, exploratory analysis and hypothesis testing to recommendations. DuckDB holds the authoritative data. An optional publishing step makes the results available in PostgreSQL and Metabase.

> **Package version 1.0.2** · Synthetic data only. Start with the [executive summary](docs/executive_summary.md) or the [project walkthrough](docs/portfolio_walkthrough.md). CI uses Python 3.11. Later versions require separate verification.

## Features

- Deterministic generation of related logistics tables
- Independent data quality checks with JSON, CSV and Markdown reports
- A DuckDB warehouse with five SQL marts and verified row grain
- Reproducible exploration, charts and Jupyter notebooks
- H1–H6 testing with effect sizes, 95% confidence intervals and model diagnostics
- Recommendations tied to evidence, pilot plans and a decision register
- Optional transactional publication from DuckDB to PostgreSQL
- Local Metabase via Docker Compose
- The doctor CLI, pytest, Ruff, mypy and GitHub Actions CI

## Findings

| Hypothesis | Result | Interpretation |
|---|---|---|
| H1 · Loading delay | `not_supported` | The binary indicator lacks support. Duration remains a secondary signal. |
| H2 · Express deliveries and lateness | `supported` | The association persists after adjustment for trip mix. |
| H3 · Breakdowns and losses | `supported` | Deliveries with breakdowns show a high concentration of losses. |
| H4 · Maintenance and breakdowns | `inconclusive` | The model is too unstable to justify changing service intervals. |
| H5 · Customer profitability | `supported` | Differences persist after adjusting for route and order mix. |
| H6 · Operational overload | `inconclusive` | Too few events for reliable segment estimates. |

These synthetic observations cannot establish causality. A `not_supported` result leaves open the possibility of an effect.

## Priorities

- **R1 Express · P1** — Pilot changes to SLA terms, resource planning and route buffers.
- **R2 Breakdowns · P1** — Pilot backup vehicles, response times and cost controls.
- **R3 Customers · P2** — Review accounts with sufficient volume, considering route mix, SLA, retention and margin.

R5 calls for more data. R6 remains on HOLD with safety limits unchanged.

## Architecture

```mermaid
flowchart LR
    A[Synthetic CSV] --> B[Data quality gate]
    B --> C[DuckDB source tables]
    C --> D[SQL analytical marts]
    D --> E[EDA and notebooks]
    D --> F[Hypothesis testing]
    E --> G[Business recommendations]
    F --> G
    D --> H[PostgreSQL staging]
    H --> I[Validation and atomic schema swap]
    I --> J[Metabase dashboards]
    K[pytest / Ruff / mypy / GitHub Actions] -. validates .-> B
    K -. validates .-> D
    K -. validates .-> H
```

## Quick start

### Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev,notebook]"
python -m delivery_pulse generate --profile demo --seed 42
python -m delivery_pulse quality \
  --input-dir data/raw --output-dir reports/quality
python -m delivery_pulse warehouse build \
  --input-dir data/raw \
  --database data/processed/delivery_pulse.duckdb
python -m delivery_pulse warehouse validate \
  --database data/processed/delivery_pulse.duckdb
python -m delivery_pulse eda \
  --database data/processed/delivery_pulse.duckdb \
  --output-dir reports
```

Windows PowerShell equivalents follow below. Continue with `hypotheses run`, `recommendations build` and optionally `publish postgres`.

## Key documents and notebooks

- [Project brief](PROJECT.md) and [roadmap](ROADMAP.md)
- [Data model](docs/data_model.md), [metrics](docs/metrics.md) and   [quality rules](docs/data_quality_rules.md)
- [DuckDB warehouse](docs/warehouse.md) and   [EDA findings](docs/eda_findings.md)
- [Protocol](docs/hypothesis_protocol.md) and   [hypothesis results](docs/hypothesis_results.md)
- [Recommendations](docs/business_recommendations.md) and   [executive summary](docs/executive_summary.md)
- [Engineering](docs/engineering.md),
  [Metabase](docs/metabase.md) and   [portfolio walkthrough](docs/portfolio_walkthrough.md)
- [01 Data Quality](notebooks/01_data_quality.ipynb),
  [02 EDA](notebooks/02_exploratory_analysis.ipynb),
  [03 Hypothesis Testing](notebooks/03_hypothesis_testing.ipynb),
  [04 Recommendations](notebooks/04_business_recommendations.ipynb).

## Limitations

- The data contain no real companies or personal records.
- Observational analysis cannot establish causation.
- The scenarios illustrate possible decisions. They cannot forecast financial results.
- PostgreSQL and Metabase are optional. DuckDB remains authoritative.
- Local Compose does not provide production security, backups, high availability or SSO.
- Real decisions require revalidation and a pilot using actual business data.

## Technology

Python 3.11+, pandas, NumPy, DuckDB, SQL, SciPy, statsmodels, matplotlib,
Jupyter, pytest, Ruff, mypy, PostgreSQL/psycopg, Metabase, Docker Compose,
GitHub Actions and Git.

## Analytical model

The model distinguishes six concepts.

- A route defines expected distance and travel time.
- An order represents a commitment to a customer.
- A delivery records how an order was fulfilled.
- Route events explain operational deviations.
- Maintenance records track fleet condition.
- Revenue and cost records describe delivery economics.

Metrics cover on-time delivery, duration and delay, profit and margin, cost per kilometre, downtime and vehicle reliability. Breakdown rates use both 10,000 km and 1,000 trip hours as denominators.

The initial contract uses RUB and UTC timestamps. The business calendar and display use `Europe/Moscow`. In financial data, `NULL` means unknown and `0` means a confirmed absence of cost.

## Documentation

- [Project brief](PROJECT.md)
- [Roadmap](ROADMAP.md)
- [Data model](docs/data_model.md)
- [Metrics](docs/metrics.md)
- [Hypotheses](docs/hypotheses.md)
- [Generation scenarios](docs/generation_scenarios.md)
- [Quality rules](docs/data_quality_rules.md)
- [DuckDB and SQL](docs/warehouse.md)
- [EDA findings and candidate hypotheses](docs/eda_findings.md)
- [Hypothesis protocol](docs/hypothesis_protocol.md)
- [Hypothesis results](docs/hypothesis_results.md)
- [Business recommendations](docs/business_recommendations.md)
- [Engineering](docs/engineering.md)
- [Metabase](docs/metabase.md)
- [Portfolio walkthrough](docs/portfolio_walkthrough.md)
- [Repository rules](AGENTS.md)

## Project structure

```text
data/         local raw and processed data, marts
docs/         model, metrics and hypotheses
notebooks/    ordered analytical walkthrough
reports/      reproducible figures and deliverables
sql/          DDL, marts, hypothesis and dashboard queries
src/          generation, quality, warehouse, analysis, publishing and CLI
tests/        unit, smoke and opt-in integration tests
.github/      CI without full generation or external publication
compose.yaml  optional PostgreSQL + Metabase
```

See [PROJECT.md](PROJECT.md) for the full layout.

## Linux installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Windows PowerShell installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Quality checks

Activate the virtual environment first. Linux and Windows use the same commands.

```text
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy src
```

## CLI

Inspect project information and workspace availability.

```text
python -m delivery_pulse info
```

Create missing local directories safely.

```text
python -m delivery_pulse init
```

`init` leaves existing files untouched. The Python core uses `pathlib.Path` and runs without Bash.

## Generate data

Use `test` for automated tests, `demo` for manual checks and `full` for the main 50,000-order dataset.

Linux:

```bash
python -m delivery_pulse generate \
  --profile demo \
  --seed 42
```

Windows PowerShell:

```powershell
python -m delivery_pulse generate `
  --profile demo `
  --seed 42
```

Available options

```text
--orders N
--seed N
--start-date YYYY-MM-DD
--months N
--output-dir PATH
--profile {test,demo,full}
--inject-quality-issues
--force
```

By default the generator writes CSV files to `data/raw` and `metadata.json` to `data/metadata`. A custom `--output-dir .../raw` uses the sibling `.../metadata` directory. Existing files are preserved unless you specify `--force`.

## Data and reproducibility

The generator uses an explicit seed and avoids global random state. Generated datasets and local databases stay outside Git and can be rebuilt locally. The project uses no secrets or real company data. Operational overload is a business event. Deliberate data defects go into a separate technical manifest accessible only to tests, outside the analytical pipeline.

Six priority hypotheses require detailed checks. Additional hypotheses are exploratory. The generator need not support every hypothesis.

## Data quality

Generate the demo dataset first, then run the independent checks. Raw CSV files stay read-only throughout.

Linux:

```bash
python -m delivery_pulse generate \
  --profile demo \
  --seed 42 \
  --output-dir data/raw

python -m delivery_pulse quality \
  --input-dir data/raw \
  --output-dir reports/quality
```

Windows PowerShell:

```powershell
python -m delivery_pulse generate `
  --profile demo `
  --seed 42 `
  --output-dir data/raw

python -m delivery_pulse quality `
  --input-dir data/raw `
  --output-dir reports/quality
```

The quality CLI accepts `--format {csv,json}`, `--fail-on {critical,error,warning}` and `--max-samples N`. Exit code 0 indicates usable data, possibly with non-blocking warnings. Code 1 signals blocking issues. Code 2 indicates invalid arguments or execution failure. Outputs include a JSON summary, a CSV issue list, a Markdown report and table profiles.

Install the minimal extra to check the notebook.

Linux:

```bash
python -m pip install -e ".[dev,notebook]"
```

## DuckDB warehouse

The build runs the quality gate, loads exactly eight expected CSV files and publishes the database atomically after validation. It leaves raw data unchanged and excludes the technical manifest.

Linux:

```bash
python -m delivery_pulse warehouse build \
  --input-dir data/raw \
  --database data/processed/delivery_pulse.duckdb

python -m delivery_pulse warehouse validate \
  --database data/processed/delivery_pulse.duckdb

python -m delivery_pulse warehouse info \
  --database data/processed/delivery_pulse.duckdb

python -m delivery_pulse warehouse baseline \
  --database data/processed/delivery_pulse.duckdb
```

Windows PowerShell:

```powershell
python -m delivery_pulse warehouse build `
  --input-dir data/raw `
  --database data/processed/delivery_pulse.duckdb

python -m delivery_pulse warehouse validate `
  --database data/processed/delivery_pulse.duckdb

python -m delivery_pulse warehouse info `
  --database data/processed/delivery_pulse.duckdb

python -m delivery_pulse warehouse baseline `
  --database data/processed/delivery_pulse.duckdb
```

Without `--force`, existing databases are preserved. `passed_with_warnings` permits a build with a visible warning. `failed` returns 1 without creating a database. See [warehouse documentation](docs/warehouse.md) for grain, lineage and NULL rules.

## Exploratory analysis

EDA reads the validated DuckDB warehouse, leaves both the database and raw files unchanged, and produces a Markdown report with separate PNGs. The observations concern synthetic data. They cannot establish causality or replace formal testing in stage 6.

Linux:

```bash
python -m delivery_pulse eda \
  --database data/processed/delivery_pulse.duckdb \
  --output-dir reports \
  --top-n 10 \
  --min-group-size 30
```

Windows PowerShell:

```powershell
python -m delivery_pulse eda `
  --database data/processed/delivery_pulse.duckdb `
  --output-dir reports `
  --top-n 10 `
  --min-group-size 30
```

Build the database with `warehouse build` before running `notebooks/02_exploratory_analysis.ipynb`. The notebook walks through the reproducible analysis. Local outputs in `reports/eda_summary.md` and `reports/figures/eda/` stay outside Git.

## Hypothesis testing

Stage 6 follows a pre-specified protocol with observational models, 95% confidence intervals and Benjamini–Hochberg correction across six primary tests. The main analysis uses `full`, 50,000 orders and seed 42.

Linux:

```bash
python -m delivery_pulse hypotheses run \
  --database data/processed/delivery_pulse.duckdb \
  --output-dir reports/hypotheses \
  --alpha 0.05 \
  --seed 42 \
  --min-group-size 90
```

Windows PowerShell:

```powershell
python -m delivery_pulse hypotheses run `
  --database data/processed/delivery_pulse.duckdb `
  --output-dir reports/hypotheses `
  --alpha 0.05 `
  --seed 42 `
  --min-group-size 90
```

`hypotheses info` displays protocol settings. Exit code 0 indicates completion without `inconclusive` results. Code 1 indicates a valid run with at least one `inconclusive` result. Code 2 indicates execution failure. A `not_supported` outcome is analytically valid.

The synthetic design is observational. Associations depend on model specification and cannot establish causality. P-values do not measure effect size. `not_supported` leaves room for an effect, while `inconclusive` supports neither conclusion. Local CSV, JSON, Markdown and PNG outputs stay outside Git. `notebooks/03_hypothesis_testing.ipynb` calls the package’s statistical functions directly.

Windows PowerShell:

```powershell
python -m pip install -e ".[dev,notebook]"
```

## Business recommendations

Stage 7 translates saved H1–H6 results into recommendation cards, scenarios, pilot plans and a decision register. It checks the frozen protocol without refitting models or modifying DuckDB or hypothesis artifacts.

Linux:

```bash
python -m delivery_pulse recommendations build \
  --database data/processed/delivery_pulse.duckdb \
  --hypothesis-results-dir reports/hypotheses \
  --output-dir reports/recommendations
```

Windows PowerShell:

```powershell
python -m delivery_pulse recommendations build `
  --database data/processed/delivery_pulse.duckdb `
  --hypothesis-results-dir reports/hypotheses `
  --output-dir reports/recommendations
```

Exit code 0 means the report has sufficient evidence for all areas. Code 1 means the report was created with some decisions blocked by insufficient data. Code 2 indicates technical failure. HOLD is a valid decision. Use `--force` to replace existing results and `--scenario-config` to supply explicit alternative assumptions in JSON.

Synthetic observational scenarios carry the label `illustrative_scenario_not_forecast`. Final decisions require a pilot on real data. The following documents cover methodology and decisions.

- [`docs/recommendation_methodology.md`](docs/recommendation_methodology.md);
- [`docs/business_recommendations.md`](docs/business_recommendations.md);
- [`docs/executive_summary.md`](docs/executive_summary.md);
- [`docs/decision_register.md`](docs/decision_register.md).

`notebooks/04_business_recommendations.ipynb` presents the package results reproducibly without repeating hypothesis tests.

## Optional PostgreSQL and Metabase setup

DuckDB remains authoritative. PostgreSQL provides a validated publishing layer for Metabase.

```mermaid
flowchart LR
    A[Synthetic CSV] --> B[Quality gate]
    B --> C[DuckDB source tables]
    C --> D[SQL marts]
    D --> E[EDA / hypotheses / recommendations]
    D --> F[PostgreSQL staging]
    F --> G[Validation + atomic schema swap]
    G --> H[Metabase]
```

Install the PostgreSQL extra.

Linux:

```bash
python -m pip install -e ".[dev,postgres]"
cp .env.example .env
python -m delivery_pulse doctor
docker compose config
docker compose up -d
python -m delivery_pulse publish postgres \
  --database data/processed/delivery_pulse.duckdb \
  --host localhost --dbname delivery_pulse --user delivery_pulse \
  --schema delivery_pulse --mode create
```

Windows PowerShell:

```powershell
python -m pip install -e ".[dev,postgres]"
Copy-Item .env.example .env
python -m delivery_pulse doctor
docker compose config
docker compose up -d
python -m delivery_pulse publish postgres `
  --database data/processed/delivery_pulse.duckdb `
  --host localhost --dbname delivery_pulse --user delivery_pulse `
  --schema delivery_pulse --mode create
```

Replace the sample password in your local `.env` before starting Compose. The publisher reads the environment variable named by `--password-env`. Keep passwords out of CLI arguments. Replacement requires both `--mode replace --force`. `--validate-only` checks the published schema without republishing.

End-to-end workflow

```text
generate → quality → warehouse build → warehouse validate → eda
→ hypotheses run → recommendations build → publish postgres → Metabase
```

Checks

```bash
python -m pytest
python -m ruff check .
python -m ruff format --check .
python -m mypy src
```

Further reading

- [engineering architecture](docs/engineering.md);
- [Metabase setup](docs/metabase.md);
- [portfolio walkthrough](docs/portfolio_walkthrough.md).

The main local workflow runs without PostgreSQL or Metabase. Synthetic observations and illustrative scenarios still require a real-data pilot before operational use.

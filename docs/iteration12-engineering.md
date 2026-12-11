# Iteration 1.2 engineering notes

## Hypotheses

H5 includes the zero reference coefficient when measuring the spread of customer fixed effects. Individual coefficient intervals are not an interval for their range; the range CI is therefore left unestimated. The primary joint F-test and separate coefficient BH family remain unchanged.

An infeasible-only selection now produces header-only coefficient/diagnostic CSV files and an inconclusive report. Figure generation supports selected hypothesis IDs. H6 can retain its pre-specified Fisher sensitivity even when its primary model is infeasible; an inconclusive result does not imply that every supporting table is empty.

## Installed wheel

Checkout SQL stays authoritative under sql/. The setuptools build command copies those resources into the wheel package; MANIFEST.in carries the source SQL into the sdist. Runtime SQL resolution uses the checkout when available and bundled resources otherwise. Writable defaults for an installed package use the current directory. scripts/wheel_smoke.py installs the actual wheel into a separate venv and generates/builds/queries outside the checkout. The full demo workflow also checks the previous main wheel to reproduce the original failure.

## Warnings

The 1.1 pytest log contains 172 Pandas4Warning occurrences: 41 from the deprecated DatetimeIndex.dayofweek alias in our generator, and 131 import-time deprecations inside Statsmodels 0.14.6. The generator now uses day_of_week. Imports of the broad Statsmodels API were replaced with the specific GLM families actually used, avoiding unrelated time-series imports. No warning category is suppressed. A later candidate pytest run reported 69 warnings; the exact final inventory is saved by scripts/warnings_plugin.py in the full demonstration artifact. Remaining upstream warnings require a tested Statsmodels/Pandas update; upgrading blindly to Statsmodels 0.15 reintroduces the known formula API incompatibility.

## Demonstration assets

The six overview figures are exported by Python/Matplotlib from a fresh synthetic 50,000-order run. They are not Metabase screenshots. Metabase is tested separately through a real native SQL query against the published PostgreSQL marts. Workflow outputs include versions, data quality, source-status reconciliation, mart counts, six hypotheses, recommendations and PostgreSQL validation. The full demonstration is opt-in via workflow_dispatch; ordinary commits do not trigger it. Temporary Codex export/format workflows and marker JSON files were removed in iteration 1.3.


Iteration 1.3: run portfolio-demo.yml manually with workflow_dispatch after the workflow is available on the default branch. The demo recalculates from source and does not download prior artifacts. Temporary export/format workflows and marker JSON files have been removed; historical evidence is retained in the local portfolio workspace.

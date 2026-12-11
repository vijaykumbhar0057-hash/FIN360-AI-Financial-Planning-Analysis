# FIN360 AI | Module 05 — Financial Planning & Analysis
**Coromandel International Limited | Consolidated financial research + illustrative FP&A case**

Author: Vijay Kumbhar | MBA/MMS Finance | B.Sc. (Hons.) Agriculture

A local learning project connecting an agricultural-inputs business with management reporting, budgeting, forecasting, cost analysis and capital allocation. Not affiliated with Coromandel; not investment advice or internal management data.

## What is included
- Published consolidated FY24–FY26 and H1 FY26/H1 FY27 P&L; FY25–FY26 balance sheet/cash-flow selections and reported segments, linked to primary NSE/company filings.
- Illustrative original FY27 half-year budget, favorable-positive static/flexible variance bridge, three scenarios, latest FY27 estimate and rolling next-12-month forecast through September 2027.
- Segment profitability, closing-balance working-capital proxies and cash-release sensitivities, independent synthetic product unit economics, CVP, cost initiative selection and capital NPV.
- Standard-library Python, 18 CSV/SQLite tables, 12 SQL reports, offline dashboard, 20-sheet Excel model, native PBIP project (10 pages, 40 visuals, 38 DAX measures), launcher registration and source-only portfolio generation.
- Default model controls and Excel/Python validation; see `output/test_results.txt`, `output/validation.csv` and Excel `Validation`.

## Default findings (INR crore unless stated)
| Item | Result |
|---|---:|
| FY26 published revenue | 31,479.54 |
| FY26 published PAT | 1,898.14 |
| FY26 derived operating EBITDA | 3,186.06 |
| FY27 illustrative original budget revenue | 33,997.90 |
| H1 FY27 actual revenue | 18,458.90 |
| H1 favorable revenue variance | +426.76 |
| H1 favorable EBITDA variance | -502.24 |
| FY27 updated base revenue estimate | 34,720.32 |
| Next 12 months base forecast revenue | 36,566.21 |
| Hypothetical working-capital release | 1,018.31 |
| Selected annual savings (independent synthetic case) | 20.00 |
| Illustrative project NPV | 13.72 |

## Architecture
Primary filings → curated input CSV and explicitly illustrative JSON → Python calculation and controls → CSV / SQLite → offline HTML and native Power BI. Excel independently uses formulas for the same default calculations. Python and Excel are separate models; input edits in Excel do not propagate to Python.

## Run locally (complete distribution)
Use Python 3.9+ on Windows, no external Python packages. Extract into `C:\FIN360_AI`, close Power BI and launcher, then run `START_FIN360_M5.bat`. See `docs/INSTALL.md`. Power BI Desktop is optional for the financial engine; native rendering, refresh and PBIX Save As must be verified there. `python pipeline.py` refreshes Python outputs; `python run_sql.py` runs SQL; `python verify_workbook.py` verifies the packaged **default** formula caches against current Python inputs. Changing assumptions requires separate Excel/Python reconciliation, not a promise of automatic synchronization.

## Sources and interpretation
See `data/sources.csv` and workbook Sources. FY25/FY26 annual results and November 2026 half-year results are consolidated. FY24 is the comparative in FY25 results. H1 FY26 is a historical comparative; the original FY27 budget is a reconstructed teaching baseline, not a timestamped actual management budget. NACL acquisition impacts year-on-year comparability. The published H1 FY26 segment sum differs from group revenue by 0.04 crore; both source values are retained and a 0.05 crore reconciliation tolerance is applied only for this bridge. Some PDF screenshot retrieval attempts were unavailable; affected annual/half-year data was transcribed from parsed primary filing tables. No independent audit is claimed.

Operating EBITDA is derived as revenue less expenses excluding finance and D&A, before other income, JV and exceptional items. Variable/fixed cost groups are proxies, not verified company cost behavior. Working capital days use closing balances, annual material/purchase/inventory cost proxy and total revenue; subsidy days are not actual subsidy collection days. Cash-after-capex excludes financing and other investment flows. Cash-release sensitivity is not a profit or assured liquidity improvement. Unit economics, cost initiatives and capex project use synthetic inputs and are not additive to company forecasts. No monthly company sales or actual internal budgets are invented. Forecasts and scenarios are illustrative, not company guidance or estimates of future market prices.

## Portfolio
Publish only the prepared source-only folder after reviewing licenses, privacy and repository contents. Do not present AI-assisted code or financial research as employment experience. Add actual Power BI screenshots after local export. See `docs/INTERVIEW.md` and `docs/PROFILE_SECTION.md`.

## Public portfolio scope
Source-only research portfolio. Market data, input files, workbook, databases and outputs are deliberately omitted. Run the full local installation package for reproduction. Power BI refresh requires local analytical CSVs.

<!-- FIN360-M5-POWERBI-GALLERY:START -->
## Actual Power BI report gallery

The following images were rendered directly from the exported ten-page Power BI Desktop report. They are static snapshots of the default research model; budgets, forecasts, cost initiatives and improvement opportunities are illustrative. No affiliation with the company is implied. Some chart labels and scrollable table rows are truncated in the original export.

### 01. Executive performance

Consolidated historical financial results (FY and half-year periods shown separately).

![Executive performance](docs/screenshots/powerbi-executive-performance.png)

### 02. Original FY27 budget

Illustrative half-year revenue, expense proxies and profit plan.

![Original FY27 budget](docs/screenshots/powerbi-budget.png)

### 03. Budget versus actual

Favourable-positive variances and EBITDA reconciliation.

![Budget versus actual](docs/screenshots/powerbi-variance-analysis.png)

### 04. Rolling forecast and scenarios

Illustrative bear, base and bull cases through September 2027.

![Rolling forecast and scenarios](docs/screenshots/powerbi-rolling-forecast.png)

### 05. Segment profitability

Reported segment results and margin comparisons; H1 FY26 revenue bridge retains the INR 0.04 crore difference.

![Segment profitability](docs/screenshots/powerbi-segment-profitability.png)

### 06. Working capital

Historical closing-balance proxies and illustrative cash-release sensitivities; not profit.

![Working capital](docs/screenshots/powerbi-working-capital.png)

### 07. Management accounting

Independent synthetic product economics, contribution, break-even and price-volume-cost bridge.

![Management accounting](docs/screenshots/powerbi-management-accounting.png)

### 08. Cost optimisation and capex

Hypothetical initiative selection and capital investment appraisal.

![Cost optimisation and capex](docs/screenshots/powerbi-cost-optimisation.png)

### 09. Validation and assumptions

51 passed pipeline controls, zero failed; illustrative assumptions disclosed.

![Validation and assumptions](docs/screenshots/powerbi-validation.png)

### 10. Primary filing source register

Company and NSE filing references.

![Primary filing source register](docs/screenshots/powerbi-source-register.png)

<!-- FIN360-M5-POWERBI-GALLERY:END -->

# Logistics DataGuard | Agentic Data Quality Assistant

[![Tests](https://github.com/Subashsuresh99/Logistics_Data_Quality_Agent/actions/workflows/tests.yml/badge.svg)](https://github.com/Subashsuresh99/Logistics_Data_Quality_Agent/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker)

## Project overview
This prototype checks transportation records for missing values, invalid distances, timestamps, zone IDs and repeated rows. It produces a remediation plan, separates suspect records after approval and displays the results in Streamlit. The optional LLM cannot execute code or invent replacement values.

## Key features
- Public NYC TLC Parquet ingestion and reproducible offline fixture.
- Five deterministic quality rules with row-level quarantine.
- Optional live LLM and clearly labelled offline policy planner.
- Strict action allowlist and explicit approval gate.
- SQLite snapshots and audit trail through the CLI.
- Streamlit and Plotly dashboard with CSV exports.
- Pytest, Docker and GitHub Actions.

## System architecture
```mermaid
flowchart TD
 A[Public Parquet or synthetic fixture] --> B[Python ingestion]
 B --> C[Quality rules]
 C --> D[Aggregate profile]
 D --> E[LLM or offline planner]
 E --> F[Strict policy validation]
 F --> G[Human approval]
 G --> H[Retained records]
 G --> I[Quarantine]
 H --> J[SQL via CLI / dashboard]
 I --> J
```

## Documentation
| Document | Link |
|---|---|
| Technical report | [Report](Report/TechnicalReport.md) |
| User manual | [Manual](Manual/UserManual.md) |
| Project poster | [Poster](Poster/ProjectPoster.md) |
| Presentation outline | [Presentation](Presentations/ProjectPresentation.md) |
| Data provenance | [Dataset](Data/README.md) |
| Project plan | [Plan](ProjectManagement/ProjectPlan.md) |
| References | [References](Documents/References.md) |

## Quick start
Python 3.11 recommended.
```bash
git clone https://github.com/Subashsuresh99/Logistics_Data_Quality_Agent.git
cd Logistics_Data_Quality_Agent
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m pytest -q
streamlit run app.py
```
For Windows PowerShell, activation is optional. Run these commands from the repository folder:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Select the synthetic fixture for an offline demo, or NYC TLC to download public data. Generate, review and approve the plan before exporting retained and quarantined records.

## Dataset
[NYC TLC trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page), January 2024 yellow taxi records. The loader reads the first 10,000 rows of six selected columns; this is not a random or representative sample. Passenger transport is used as a proxy domain, not freight logistics. No emissions are inferred. Source data are not redistributed.

## Quality rules
| Rule | Remediation |
|---|---|
| Missing selected field | Quarantine |
| Distance outside 0.001–500 miles or nonnumeric | Quarantine |
| Duration outside 0.001–1440 minutes or invalid timestamp | Quarantine |
| Zone outside 1–265 | Quarantine |
| Duplicate across projected fields | Quarantine repeated row |

These are illustrative project policies, not official TLC standards. Matching projected fields is not proof of identical trips.

## SQL and workflow automation
```bash
python run.py --approve
python run.py --real --approve
```
CLI writes latest snapshots and appends audit records in quality.db.
```sql
SELECT COUNT(*) FROM quarantine;
SELECT PULocationID, COUNT(*) AS trips FROM clean_trips GROUP BY PULocationID ORDER BY trips DESC;
SELECT * FROM audit;
```

## Live LLM
Set OPENAI_API_KEY in your environment; optionally set LLM_MODEL (default gpt-4.1-mini). Select live mode or run python run.py --live --approve. Only aggregate counts are sent. API usage may incur costs. Offline mode is deterministic, not an LLM. Live inference remains unverified. The agent proposes only structured actions and the validator rejects any deviation from the fixed policy.

## Results and visualisation
![Verified synthetic fixture results](ProjectAnalysisVisualizations/results.svg)
| Metric | Verified fixture |
|---|---:|
| Input rows | 7 |
| Flagged rows | 5 |
| Retained rows | 2 |
| Initial pass rate | 28.57% |
| Retained pass rate | 100% |
| Retention | 28.57% |

Four automated tests passed locally, and the [GitHub Actions test workflow also passed](https://github.com/Subashsuresh99/Logistics_Data_Quality_Agent/actions/runs/46885319481). Test cases: fixture, approval gate, invalid plan rejection and SQL persistence. The after rate excludes quarantined rows; it does not mean source values were repaired. The illustration is a result chart, not a dashboard screenshot.

## Real dataset evaluation
Run the Real dataset evaluation workflow under GitHub Actions manually, or use the real-data CLI command. Download the workflow artifact for the measured report. Real-data execution is pending because the local environment could not resolve the dataset host. The dashboard and live LLM have not been runtime-verified.

## Repository structure
```
quality.py                    # ingestion, validation, agent, SQL
app.py                        # interactive dashboard
run.py                        # CLI
tests/                        # automated tests
Data/                         # provenance
Documents/                    # references
Manual/                       # user guide
Report/                       # technical report
Poster/                       # poster content
Presentations/                # presentation outline
ProjectManagement/            # plan
ProjectAnalysisVisualizations/ # measured fixture chart
.github/workflows/            # CI and manual real-data evaluation
```

## Docker
```bash
docker build -t logistics-dataguard .
docker run --rm -p 8501:8501 logistics-dataguard
```
Open localhost:8501. Docker build is not yet verified.

## Limitations and future work
Production trip identity, stronger schema checks, PostgreSQL, transactional run-level lineage, authenticated deployment and comparative LLM evaluation. The agent is intentionally constrained; no autonomous repair or superior AI accuracy is claimed. AI assistance was used to develop the initial prototype and documentation. Real-data evaluation and independent hands-on verification remain necessary.

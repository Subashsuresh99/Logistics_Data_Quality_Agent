# Project presentation
## 1. Motivation
Reliable transportation data supports credible operational analysis.
## 2. Dataset
NYC TLC yellow taxi data, January 2024, first 10,000 rows; offline synthetic fixture.
## 3. Architecture
Ingest → profile → propose → validate → approve → quarantine → analyse.
## 4. Quality controls
Missing fields, invalid distances, durations, zones and projected duplicates.
## 5. Agent safety
Aggregate-only prompt, allowlisted actions, explicit approval.
## 6. Dashboard and results
![Fixture results](../ProjectAnalysisVisualizations/results.svg)
## 7. Evaluation and next steps
Four local tests passed. Real-data run, live AI and dashboard runtime verification remain pending.

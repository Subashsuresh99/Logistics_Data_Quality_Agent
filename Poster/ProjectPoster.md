# Logistics DataGuard
**Reliable transportation data, controlled AI recommendations**
## Challenge
Inconsistent trip data can distort analytics and operational decisions.
## Approach
Public transport data → Python ETL → quality rules → constrained AI plan → human approval → SQL and dashboard.
## Demonstration
7 synthetic input rows | 5 flagged | 2 retained | 4 local tests passed.
## Key safeguards
Only aggregate metrics sent to the optional LLM; no generated code executed; no fabricated repairs; suspect rows quarantined.
![Fixture results](../ProjectAnalysisVisualizations/results.svg)
Real data and live LLM evaluation pending.

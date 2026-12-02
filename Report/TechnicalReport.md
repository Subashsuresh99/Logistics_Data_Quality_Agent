# Technical report | Logistics DataGuard
## Problem
Transportation analytics depend on trustworthy trip data. Invalid distances, timestamps, zone IDs and repeated projected records can distort downstream KPIs.
## Method
A Python pipeline reads six columns from public NYC TLC Parquet or a synthetic fixture. Five deterministic rules produce independent row masks. An aggregate profile is supplied to a policy planner or optional LLM. A strict allowlist validates the complete proposed action set; an explicit approval gate precedes quarantine. No generated SQL or code is executed. SQLite retains latest raw, clean and quarantine snapshots and appends an audit entry.
## Evaluation
Four local tests passed: fixture counts, approval gate, rejected plan and SQL persistence. Synthetic fixture: 7 input rows, 5 flagged, 2 retained, 28.57% input pass rate and 100% retained pass rate. This is not a real-data performance claim or proof of corrected underlying values. Rule counts overlap. Real-data evaluation and live LLM execution remain unverified; the local environment could not resolve the dataset host.
## Limitations
Projected duplicates are not proof of duplicate trips. Rules are illustrative. No emissions are calculated. The LLM only selects a fixed policy, so no superiority over offline rules is claimed. No authenticated multi-user deployment, PostgreSQL, or transactional run-level lineage. Future work: reliable trip IDs, stronger schema validation, persistent run metadata and comparative evaluation of agent recommendations.

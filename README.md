# GA4 to PostgreSQL Data Pipeline: QA Validation & Analytics Tests

## Overview
This repo contains automated QA tests for validating a GA4 (Google Analytics 4) data pipeline ingesting into PostgreSQL. Built for mid-level SQA/Data Analyst roles, it covers:
- **ETL Testing**: Data loading, transformation, and insertion.
- **Schema Reviews**: Column/type/null checks.
- **Validation**: Accuracy (sample queries), completeness (row counts), integrity (no data loss).
- **Integration Tie-In**: Preps for Looker Studio dashboard sync (e.g., query outputs match expected viz).

Inspired by real-world impacts: Reviewed requirements for discrepancies, queried datasets for sync validation, automated monthly reporting.

**Skills Demonstrated**: Data Analysis, QA Testing, PostgreSQL (mocked via SQLite for portability), QA Engineering.

## Setup
1. Clone: `git clone <your-repo-url>`
2. Install deps: `pip install -r requirements.txt`
3. Run tests: `python test_pipeline.py`
   - Uses sample data; extend to real GA4 exports.
4. For Production: Swap SQLite for PostgreSQL (see comments in `test_pipeline.py`).

## Tests Breakdown
- `test_row_count_completeness`: Ensures no data loss in ETL.
- `test_data_integrity_sample_values`: Spot-checks values post-ingestion.
- `test_schema_validation`: Verifies table schema matches requirements.

## Extending for Looker Studio
- Add test: Query DB → Export to CSV → Assert against dashboard metrics (e.g., session counts).

## Run Results (Sample)
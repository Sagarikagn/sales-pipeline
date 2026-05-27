# Sales Data Pipeline

A Python ETL pipeline that processes raw sales data — validates, cleans,
analyses and exports it.

## Tech used
- Python 3.11
- Pandas
- python-dotenv
- logging

## How to run
pip install -r requirements.txt
python pipeline.py

## Pipeline stages
1. Extract  — reads raw CSV
2. Validate — separates valid from invalid rows
3. Transform — cleans types, fills nulls, adds revenue column
4. Analyse  — GroupBy summary by category and region
5. Export   — writes clean CSV, JSON summary, and invalid rows log

## Output
- output/clean_sales.csv
- output/summary.json
- output/invalid_rows.csv
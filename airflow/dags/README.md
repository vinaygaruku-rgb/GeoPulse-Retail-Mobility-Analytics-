# GeoPulse - Airflow Pipeline

## Overview
This folder contains the Apache Airflow workflow designed to automate the GeoPulse data processing pipeline.

## Pipeline File
`dags/geopulse_daily_pipeline.py`

## Pipeline Tasks

1. **Dataset Validation:** Checks the input CSV file and required columns.
2. **Data Cleaning:** Converts timestamps, removes missing records and duplicates.
3. **Device Visit Analysis:** Calculates the number of unique retail locations visited by each device.
4. **Location Overlap Analysis:** Identifies retail location pairs sharing device IDs.

## Execution Schedule
The DAG is configured with a daily schedule (`@daily`).

## Input Dataset
`data/raw/mobile_device_pings.csv`

## Output Files
- `airflow_cleaned_pings.csv`
- `airflow_device_visits.csv`
- `airflow_location_overlap.csv`

These files are saved in `data/processed/`.

## Technology Used
- Python
- Apache Airflow
- Pandas

## Current Status
The Airflow DAG and task definitions have been created. Environment setup and actual DAG execution testing are pending.

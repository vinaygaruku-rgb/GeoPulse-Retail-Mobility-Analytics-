
from datetime import datetime
from pathlib import Path

import pandas as pd
from airflow import DAG
from airflow.operators.python import PythonOperator


# Project directory
BASE_DIR = Path(__file__).resolve().parents[2]

RAW_FILE = BASE_DIR / "data" / "raw" / "mobile_device_pings.csv"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


# Task 1: Validate input dataset
def validate_dataset():
    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {RAW_FILE}"
        )

    df = pd.read_csv(RAW_FILE)

    required_columns = [
        "DEVICE_ID",
        "LOCATION_ID",
        "LATITUDE",
        "LONGITUDE",
        "TIMESTAMP"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError("Dataset is empty")

    print("Dataset validation successful!")


# Task 2: Clean dataset
def clean_dataset():
    df = pd.read_csv(RAW_FILE)

    df["TIMESTAMP"] = pd.to_datetime(
        df["TIMESTAMP"], errors="coerce"
    )

    df = df.dropna(
        subset=["DEVICE_ID", "LOCATION_ID", "TIMESTAMP"]
    )

    df = df.drop_duplicates()

    PROCESSED_DIR.mkdir(
        parents=True, exist_ok=True
    )

    cleaned_file = PROCESSED_DIR / "airflow_cleaned_pings.csv"

    df.to_csv(cleaned_file, index=False)

    print("Cleaned dataset saved!")


# Task 3: Device visit analysis
def device_visit_analysis():
    cleaned_file = PROCESSED_DIR / "airflow_cleaned_pings.csv"
    df = pd.read_csv(cleaned_file)

    visits = (
        df.groupby("DEVICE_ID")["LOCATION_ID"]
        .nunique()
        .reset_index()
    )

    visits.columns = [
        "DEVICE_ID",
        "TOTAL_LOCATIONS_VISITED"
    ]

    visits.to_csv(
        PROCESSED_DIR / "airflow_device_visits.csv",
        index=False
    )

    print("Device visit analysis completed!")


# Task 4: Location overlap analysis
def location_overlap_analysis():
    cleaned_file = PROCESSED_DIR / "airflow_cleaned_pings.csv"
    df = pd.read_csv(cleaned_file)

    location_devices = (
        df.groupby("LOCATION_ID")["DEVICE_ID"]
        .apply(set)
        .to_dict()
    )

    from itertools import combinations

    results = []

    for loc1, loc2 in combinations(
        sorted(location_devices.keys()), 2
    ):
        shared = (
            location_devices[loc1]
            & location_devices[loc2]
        )

        results.append({
            "LOCATION_1": loc1,
            "LOCATION_2": loc2,
            "SHARED_DEVICES": len(shared)
        })

    overlap_df = pd.DataFrame(results)

    overlap_df = overlap_df.sort_values(
        "SHARED_DEVICES",
        ascending=False
    )

    overlap_df.to_csv(
        PROCESSED_DIR / "airflow_location_overlap.csv",
        index=False
    )

    print("Location overlap analysis completed!")


# Define daily Airflow workflow
with DAG(
    dag_id="geopulse_daily_pipeline",
    start_date=datetime(2025, 1, 1),
    schedule_interval="@daily",
    catchup=False,
    tags=["GeoPulse", "Retail Analytics"]
) as dag:

    validate_task = PythonOperator(
        task_id="validate_dataset",
        python_callable=validate_dataset
    )

    clean_task = PythonOperator(
        task_id="clean_dataset",
        python_callable=clean_dataset
    )

    device_task = PythonOperator(
        task_id="device_visit_analysis",
        python_callable=device_visit_analysis
    )

    overlap_task = PythonOperator(
        task_id="location_overlap_analysis",
        python_callable=location_overlap_analysis
    )

    validate_task >> clean_task >> [
        device_task,
        overlap_task
    ]


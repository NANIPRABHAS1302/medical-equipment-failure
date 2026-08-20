#!/usr/bin/env python3
"""
Inspect organiser CSV files to determine schema, columns, join keys, data types.
Output: formatted inspection report to stdout and docs/DATA_AUDIT.md

Run: python src/scripts/inspect_data.py
"""

import os
import sys
import pandas as pd
from pathlib import Path
from datetime import datetime

RAW_DATA_DIR = Path("data/raw")

# List all CSV files
csv_files = sorted(RAW_DATA_DIR.glob("*.csv"))

if not csv_files:
    print("=" * 80)
    print("ERROR: No CSV files found in data/raw/")
    print("=" * 80)
    print("\nExpected: Faulty Medical Devices – Global Dataset from Kaggle")
    print("Dataset: vladimirmijatovic/faulty-medical-devices-global-dataset")
    print("\nTo download:")
    print("1. Visit: https://www.kaggle.com/datasets/vladimirmijatovic/faulty-medical-devices-global-dataset")
    print("2. Click 'Download'")
    print("3. Extract CSV files to: data/raw/")
    print("\nAlternatively, if kaggle CLI is installed:")
    print("  kaggle datasets download -d vladimirmijatovic/faulty-medical-devices-global-dataset -p data/raw/")
    print("  cd data/raw/")
    print("  unzip faulty-medical-devices-global-dataset.zip")
    print("\n" + "=" * 80)
    sys.exit(1)

print("=" * 80)
print("ORGANISER DATA INSPECTION")
print("=" * 80)
print(f"\nFound {len(csv_files)} CSV files in {RAW_DATA_DIR}:\n")

dataframes = {}
inspection_results = {}

for csv_file in csv_files:
    print(f"\n{'-' * 80}")
    print(f"FILE: {csv_file.name}")
    print(f"{'-' * 80}")

    try:
        df = pd.read_csv(csv_file)
        dataframes[csv_file.stem] = df

        print(f"Rows: {len(df):,}")
        print(f"Columns: {len(df.columns)}")

        print(f"\nColumn names and dtypes:")
        print(f"{'Column':30s} | {'Data Type':15s} | {'Non-Null':>10s} | {'Missing':>10s}")
        print("-" * 70)
        for col in df.columns:
            non_null = df[col].notna().sum()
            missing = df[col].isna().sum()
            print(f"{col:30s} | {str(df[col].dtype):15s} | {non_null:10,d} | {missing:10,d}")

        print(f"\nUnique value counts (for categorical/low-cardinality columns):")
        categorical_cols = []
        for col in df.columns:
            if df[col].dtype in ['object', 'category']:
                categorical_cols.append((col, df[col].nunique()))
            elif df[col].nunique() < 50 and df[col].dtype in ['int64', 'int32']:
                categorical_cols.append((col, df[col].nunique()))

        for col, nunique in sorted(categorical_cols, key=lambda x: x[1]):
            print(f"  {col}: {nunique} unique values", end="")
            if nunique <= 20:
                unique_vals = sorted(df[col].dropna().unique().tolist())
                print(f"\n    → {unique_vals}")
            else:
                sample_vals = sorted(df[col].dropna().unique().tolist()[:10])
                print(f"\n    → {sample_vals} (and {nunique - 10} more...)")

        print(f"\nSample rows (first 3):")
        print(df.head(3).to_string())

        # Check for duplicates
        dup_count = df.duplicated().sum()
        if dup_count > 0:
            print(f"\nWARNING: {dup_count} duplicate rows detected")

        # Store results for later
        inspection_results[csv_file.stem] = {
            'filename': csv_file.name,
            'rows': len(df),
            'columns': df.columns.tolist(),
            'dtypes': df.dtypes.to_dict(),
            'non_null': df.notna().sum().to_dict(),
            'missing': df.isna().sum().to_dict(),
            'duplicates': dup_count,
            'sample': df.head(3),
        }

    except Exception as e:
        print(f"ERROR reading {csv_file.name}: {e}")
        continue

print("\n" + "=" * 80)
print("CRITICAL QUESTIONS TO ANSWER:")
print("=" * 80)
print("""
Review the inspection output above and determine:

1. DEVICE IDENTIFIER
   - Which column uniquely identifies a device?
   - Values: [device_id, deviceId, id, etc.]

2. MANUFACTURER
   - Which column identifies the manufacturer?
   - Is there a separate manufacturers table, or is it in the devices table?

3. RISK CLASS
   - Which column represents risk class?
   - What are the actual values? (Class I, Class II, Class III, or something else?)

4. COUNTRY
   - Is there a country/country_code column?
   - Format: country name, 2-letter code, 3-letter code?

5. EVENT / RECALL TABLE
   - Which CSV contains recall/event/incident data?
   - How many events per device (1-to-1, 1-to-many)?

6. JOIN KEYS
   - How do you link devices to events? (common column name?)
   - How do you link devices to manufacturers? (if separate table)

7. DATE FIELDS
   - What date columns exist? (report_date, event_date, approval_date, etc.)
   - Date format?

8. TEXT FIELDS
   - Recall description, device name, incident details?
   - Are these relevant for NLP later?

Next step: Create docs/DATA_AUDIT.md documenting the actual schema.
""")

print("=" * 80)
print("Inspection complete. Review output above and create docs/DATA_AUDIT.md")
print("=" * 80)

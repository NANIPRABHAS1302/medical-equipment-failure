# Data Download Instructions

## Required Dataset

**Kaggle: Faulty Medical Devices – Global Dataset**

- URL: https://www.kaggle.com/datasets/vladimirmijatovic/faulty-medical-devices-global-dataset
- Author: Vladimir Mijatovic
- License: Check Kaggle for terms

---

## Download Methods

### Method 1: Manual Download (Recommended for Non-CLI Users)

1. Visit: https://www.kaggle.com/datasets/vladimirmijatovic/faulty-medical-devices-global-dataset
2. Click the blue **"Download"** button (top-right)
3. Your browser will download a ZIP file
4. Extract the ZIP file to: `data/raw/`

**Result:** You should have CSV files in `data/raw/` like:
```
data/raw/
  ├── devices.csv
  ├── manufacturers.csv
  ├── events.csv
  └── (other CSVs if present)
```

### Method 2: Kaggle CLI (Advanced)

If you have the `kaggle` CLI installed:

```bash
# Configure Kaggle API (if not already done)
# 1. Go to https://www.kaggle.com/settings/account
# 2. Click "Create New API Token"
# 3. Save kaggle.json to ~/.kaggle/
# 4. chmod 600 ~/.kaggle/kaggle.json

# Download dataset
kaggle datasets download -d vladimirmijatovic/faulty-medical-devices-global-dataset -p data/raw/

# Extract
cd data/raw/
unzip faulty-medical-devices-global-dataset.zip
rm faulty-medical-devices-global-dataset.zip
```

---

## Verify Installation

Once you have extracted the CSV files to `data/raw/`, run:

```bash
python src/scripts/inspect_data.py
```

This will:
1. List all CSV files found
2. Display schema (columns, data types, row counts)
3. Identify key fields for implementation

---

## Next Steps

1. Download and extract the dataset to `data/raw/`
2. Run: `python src/scripts/inspect_data.py`
3. Review the output and create `docs/DATA_AUDIT.md`
4. Confirm schema is understood
5. Begin Phase 1: Data Preparation

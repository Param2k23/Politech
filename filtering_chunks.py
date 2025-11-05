import pandas as pd
from pathlib import Path
import ast

# --- Configuration ---
BASE_DIR = Path(__file__).parent
INPUT_DIR = BASE_DIR / "chunked_csvs"
OUTPUT_DIR = BASE_DIR / "filtered_csvs"
OUTPUT_DIR.mkdir(exist_ok=True)

# *** PLEASE UPDATE THIS ***
# Assumed name of the date column in your CSVs
DATE_COLUMN_NAME = 'date' 

# Date range to filter (inclusive)
START_DATE = '2024-07-10'
END_DATE = '2024-07-16'
# --- End Configuration ---

print(f"Filtering data between {START_DATE} and {END_DATE}...")

for i in range(24):
    fname = f"processed_chunk_{i}.csv"
    in_path = INPUT_DIR / fname
    if not in_path.exists():
        print(f"Skipping missing file: {in_path}")
        continue

    try:
        df = pd.read_csv(in_path)
        print(f"Read {len(df)} rows from {in_path}")
    except Exception as e:
        print(f"Error reading {in_path}: {e}")
        continue

    # --- Column Validation ---
    if "links" not in df.columns:
        print(f"Missing 'links' column in {fname}, skipping")
        continue
        
    if DATE_COLUMN_NAME not in df.columns:
        print(f"Missing date column '{DATE_COLUMN_NAME}' in {fname}, skipping")
        continue

    # --- Date Filtering (New) ---
    try:
        # Convert date column to datetime objects (errors='coerce' turns bad dates into NaT)
        df[DATE_COLUMN_NAME] = pd.to_datetime(df[DATE_COLUMN_NAME], errors='coerce')
        
        # Drop rows where date conversion failed
        original_rows = len(df)
        df = df.dropna(subset=[DATE_COLUMN_NAME])
        if original_rows > len(df):
            print(f"Dropped {original_rows - len(df)} rows with unparseable dates.")

        # Apply the date range filter
        df = df[
            (df[DATE_COLUMN_NAME] >= START_DATE) &
            (df[DATE_COLUMN_NAME] <= END_DATE)
        ]
        
        if len(df) == 0:
            print(f"No rows within date range {START_DATE} to {END_DATE} for {fname}. Skipping.")
            continue
        print(f"Found {len(df)} rows within date range.")

    except Exception as e:
        print(f"Error processing dates in {fname}: {e}. Skipping.")
        continue

    # --- Links Processing (Original Logic) ---

    # Convert 'links' column from string to list if needed
    try:
        df['links'] = df['links'].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
    except Exception as e:
        print(f"Error parsing 'links' column (ast.literal_eval) in {fname}: {e}. Skipping.")
        continue

    # Keep only rows where 'links' contains at least one link
    # Added .copy() to prevent SettingWithCopyWarning
    filtered = df[df['links'].apply(lambda x: isinstance(x, list) and len(x) > 0)].copy()

    if len(filtered) == 0:
        print(f"No rows with valid links found in {fname} after date filtering. Skipping.")
        continue

    # Extract expanded_url from the first link and create a new 'domain' column
    # This now operates on the 'filtered' copy, which is safe
    filtered['domain'] = filtered['links'].apply(lambda x: x[0]['expanded_url'] if isinstance(x, list) and len(x) > 0 and 'expanded_url' in x[0] else None)

    # --- Save Output ---
    out_path = OUTPUT_DIR / f"filtered_{fname}"
    filtered.to_csv(out_path, index=False)
    print(f"Wrote {len(filtered)} filtered rows to {out_path}\n")

print("Processing complete.")
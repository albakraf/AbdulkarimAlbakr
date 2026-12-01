"""
DS620 Data Visualization Project - data preparation script
Dataset : San Francisco 311 Cases (DataSF, dataset id vw6y-z8j6), requests opened 1 Jan - 31 Dec 2025
Input   : SF311_2025_raw.csv   (exported from the DataSF Socrata API, 12 columns)
Output  : SF311_2025_StreetCleaning_clean.csv  (row-level table loaded into Tableau)
          prep_log.txt                          (record counts for every cleaning rule)
Run     : python prepare_sf311.py
Requires: Python 3.9+, pandas
"""
import pandas as pd

RAW = "SF311_2025_raw.csv"
OUT = "SF311_2025_StreetCleaning_clean.csv"
LOG = "prep_log.txt"
log = []

def note(msg):
    print(msg)
    log.append(msg)

# 1. Load ------------------------------------------------------------------
df = pd.read_csv(RAW, dtype=str)
note(f"Raw records (all 311 request types, 2025): {len(df):,}")
note(f"Duplicate service_request_id values: {df['service_request_id'].duplicated().sum():,}")

# 2. Scope: Street and Sidewalk Cleaning requests ---------------------------
share = (df["service_name"] == "Street and Sidewalk Cleaning").mean()
df = df[df["service_name"] == "Street and Sidewalk Cleaning"].copy()
note(f"Street and Sidewalk Cleaning records: {len(df):,} ({share:.1%} of all 2025 requests)")

# 3. Remove test submissions ---------------------------------------------------
n0 = len(df)
df = df[df["source"].fillna("") != "Test"]
note(f"Removed source = 'Test': {n0 - len(df):,} -> {len(df):,} records")

# 4. Types and calculated fields ---------------------------------------------
df["requested_datetime"] = pd.to_datetime(df["requested_datetime"])
df["closed_datetime"] = pd.to_datetime(df["closed_date"])
df["resolution_hours"] = (df["closed_datetime"] - df["requested_datetime"]).dt.total_seconds() / 3600

# Duration is valid only for closed requests with a non-negative time to close.
df["duration_valid"] = df["resolution_hours"].notna() & (df["resolution_hours"] >= 0)
note(f"Open / no close date (excluded from time-to-close only): {df['resolution_hours'].isna().sum():,}")
note(f"Negative time to close (data error, excluded from time-to-close only): {(df['resolution_hours'] < 0).sum():,}")
df.loc[~df["duration_valid"], "resolution_hours"] = None
df["closed_within_24h"] = (df["resolution_hours"] <= 24).where(df["duration_valid"])

# Responder group (simplifies 20+ agency labels)
def responder(a):
    a = str(a)
    if a.startswith("PW"):
        return "Public Works"
    if a.startswith("Recology"):
        return "Recology"
    if a.startswith("CBD"):
        return "Community Benefit District"
    return "Other"
df["responder_group"] = df["agency_responsible"].map(responder)

df["neighborhood"] = df["analysis_neighborhood"].fillna("Unknown")
note(f"Missing neighborhood (labelled 'Unknown', kept in city totals): {(df['neighborhood'] == 'Unknown').sum():,}")
df["supervisor_district"] = pd.to_numeric(df["supervisor_district"], errors="coerce").astype("Int64")
df["source"] = df["source"].fillna("Unknown")
df["latitude"] = pd.to_numeric(df["lat"], errors="coerce")
df["longitude"] = pd.to_numeric(df["long"], errors="coerce")

# 5. Keep only the columns used in Tableau -----------------------------------
cols = ["service_request_id", "requested_datetime", "closed_datetime", "status_description",
        "responder_group", "agency_responsible", "source", "neighborhood", "supervisor_district",
        "latitude", "longitude", "resolution_hours", "duration_valid", "closed_within_24h"]
df = df[cols].sort_values("requested_datetime")
df.to_csv(OUT, index=False, date_format="%Y-%m-%d %H:%M:%S")
note(f"Final analysis table: {len(df):,} rows, {len(cols)} columns -> {OUT}")

# 6. Descriptive statistics reported in the report -----------------------------
v = df[df["duration_valid"]]
note(f"Valid time-to-close records: {len(v):,}")
note(f"Median hours to close: {v['resolution_hours'].median():.1f}; "
     f"mean: {v['resolution_hours'].mean():.1f}; 90th percentile: {v['resolution_hours'].quantile(.9):.1f}")
note(f"Share closed within 24 h: {v['closed_within_24h'].mean():.1%}")

with open(LOG, "w", encoding="utf-8") as f:
    f.write("\n".join(log) + "\n")

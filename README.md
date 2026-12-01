# DS620 Data Visualization Project – SF 311 Street Cleaning.

**Student:** Abdulkarim Albakr (G250000394).

Dashboard question: *Where and when do street-cleaning requests wait longest to be resolved in 2025, and what drives the difference?*
Audience: San Francisco Public Works operations managers.

## Files

| File | What it is |
|---|---|
| `SF311_StreetCleaning_2025.twbx` | Tableau packaged workbook (dashboard + data extract). **Open this file.** |
| `SF311_StreetCleaning_2025.twb` | Same workbook without packaged data (reads the clean CSV from this folder) |
| `SF311_2025_raw.csv` | Raw export from DataSF (all 2025 311 requests, 12 columns) |
| `SF311_2025_StreetCleaning_clean.csv` | Clean analysis table produced by the script (353,914 rows, 14 columns) |
| `prepare_sf311.py` | Python data-preparation script |
| `prep_log.txt` | Record counts for every cleaning step |
| `AbdulkarimAlbakr_G250000394_DS620.docx` / `.pdf` | Project report |
| `AbdulkarimAlbakr_Presentation.pptx` | Presentation |
| `Contribution_Statement.docx` | Contribution of each student |

## How to open the dashboard

1. Install Tableau Public or Tableau Desktop, version 2026.2 or later.
2. Open `SF311_StreetCleaning_2025.twbx` (File → Open).
3. Go to the **SF Street Cleaning 2025** dashboard tab.
4. Use the **Responder** drop-down (top right) to switch between All responders, Public Works, Recology, Community Benefit District and Other. Hover over any mark to see its tooltip.

The map needs an internet connection to load the background tiles.

## How to reproduce the data

1. Download the raw data from the DataSF API and save it as `SF311_2025_raw.csv`. Use this query (requests opened in 2025, 12 columns):
   `https://data.sfgov.org/resource/vw6y-z8j6.csv?$select=service_request_id,requested_datetime,closed_date,status_description,agency_responsible,service_name,service_subtype,source,supervisor_district,analysis_neighborhood,lat,long&$where=requested_datetime between '2025-01-01T00:00:00' and '2025-12-31T23:59:59'&$limit=2000000`
2. Install Python 3.9+ and pandas (`pip install pandas`).
3. Run `python prepare_sf311.py` in this folder. It writes `SF311_2025_StreetCleaning_clean.csv` and `prep_log.txt`.
4. If the folder is moved, open the `.twb` and use Data → Edit Data Source to point to the new CSV location (the `.twbx` needs no change).

## Data source and terms

City and County of San Francisco, *311 Cases* (dataset id vw6y-z8j6), DataSF open data portal: https://data.sfgov.org/City-Infrastructure/311-Cases/vw6y-z8j6. Retrieved 16 November 2026. Used under the DataSF open-data terms of use. The analysis uses neighborhood-level aggregates only; no personal information is displayed.

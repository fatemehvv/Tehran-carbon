#!/usr/bin/env bash
# RQ1 v2 chain: inputs -> weather -> (per year) L1, L2 prep, L2, L3 -> comparison tables.
# Usage: bash run_rq1_all.sh            (variant v2, both years)
#        RQ1_VARIANT=v1 bash run_rq1_all.sh   (original modelling choices, for comparison)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PY:-python3}
export OPENCV_LOG_LEVEL=ERROR
V=${RQ1_VARIANT:-v2}
step() { echo; echo "================ $1"; }

step "0a. year-specific transport inputs from the raw Excel files"
"$PY" build_inputs_v2.py
step "0b. weather (ERA5, bias-corrected) for both years"
"$PY" prep_weather_era5.py
step "0c. 1402 satellite district-month table (adds ODIAC 2023 automatically if the crops are in inputs/odiac_2023)"
TEHRAN_YEAR=1402 "$PY" prep_satellite_year.py
for Y in 1403 1402; do
  step "1. L1 sector totals $Y ($V)";      RQ1_VARIANT=$V TEHRAN_YEAR=$Y "$PY" l1_sector_totals.py
  step "2. L2 OD matrix $Y ($V)";          RQ1_VARIANT=$V TEHRAN_YEAR=$Y "$PY" l2_prep.py
  step "3. L2 allocation $Y ($V)";         RQ1_VARIANT=$V TEHRAN_YEAR=$Y "$PY" l2_allocate.py
  step "4. L3 evidence + DS + H1 $Y ($V)"; RQ1_VARIANT=$V TEHRAN_YEAR=$Y "$PY" l3_evidence.py
done
step "5. QA (Shahbazi CO2-only harmonised, energy cross-check, speed curve)"
RQ1_VARIANT=$V "$PY" qa_advisor_checks.py
if [ "$V" = "v2" ]; then
  step "6. copy results into the old layout for the RQ2 package (for_rq2/)"; "$PY" export_for_rq2.py
  step "7. checklist of source numbers (Source_Numbers_Checklist.xlsx)"; "$PY" build_source_checklist.py
fi
echo; echo "Done. Results in outputs/$V/<year>/{L1,L2prep,L2,L3}, outputs/$V/QA and for_rq2/"

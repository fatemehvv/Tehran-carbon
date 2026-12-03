#!/usr/bin/env bash
# Effect of each v2 correction: v2 with ONE option switched back to its v1 value.
set -uo pipefail
cd "$(dirname "$0")"
export OPENCV_LOG_LEVEL=ERROR
run() {  # $1 year, $2 RQ1_SET
  for s in l1_sector_totals.py l2_prep.py l2_allocate.py l3_evidence.py; do
    RQ1_VARIANT=v2 RQ1_SET="$2" TEHRAN_YEAR=$1 python3 $s > /dev/null 2>&1 || echo "FAILED $1 $2 $s"
  done
  echo "done $1 $2"
}
for o in scale_od_to_total_trips=0 statistical_counties=0 calibrate_peak=0 alpha_energy_basis=0 commercial_excl_industrial=0; do
  run 1403 "$o"
done
run 1402 year_specific_transport=0
run 1402 gasoline_1402_rule=national_119

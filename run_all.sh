#!/usr/bin/env bash
# Runs steps 1-11 of the replication (README §3.1). Run from the repository root.
# NAEC_DATA must point to the folder with the NAEC extracts (trailing slash), or the
# extracts must be in data/naec/.
set -euo pipefail
cd "$(dirname "$0")/code"
run() { echo "== $1"; python "$1"; }
# Step 1 (build.py) is executed inside app.py, es3.py, did.py, h3est.py and h4est.py.
# Step 2: applicant panel and event study
run app.py; run es2.py; run es3.py
# Step 3: robustness, HonestDiD inputs, randomisation inference
run rob.py; run idn.py; run hd_prep.py; run ri.py
# Step 4: concurrent changes
run conc.py; run conc2.py
# Step 5: deferred-acceptance simulations (need apps3.pkl; chk6/chk7 need apps4.pkl from step 6)
run sim_val.py; run sim3.py; run cf.py; run cf2.py; run cf3.py; run cf4.py; run sim2.py; run sim4.py
# Step 6: costs
run h3est.py
run chk6.py; run chk7.py
# Step 7: geography
run h4est.py; run geo.py
# Step 8: grant cut-offs, then Table 3 and Figures 2-3 aggregates
run rd.py; run rd2.py; run rds.py; run rds2.py; run rds3.py; run table_outputs.py
# Step 9: mechanism
run ri_shift.py; run mech.py; run mech_es.py
# Step 10: programme-level means
run did.py; run es.py
# Step 11: descriptives
run desc.py
echo "Done. Aggregate outputs are in results/."

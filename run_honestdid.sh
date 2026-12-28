#!/usr/bin/env bash
# Rambachan-Roth sensitivity analysis (Table 6), in its own environment.
# Needs code/hd_inputs.npz from hd_prep.py (run_all.sh, step 3).
set -euo pipefail
cd "$(dirname "$0")"
python -m venv .hdenv && source .hdenv/bin/activate
pip install -r requirements-honestdid.txt
cd code
python hd_patch.py           # numpy-2 fix for honestdid 0.1.1
python hd_run2.py            # relative magnitudes  -> results/hd_rm_*.csv
python hd_run3.py            # smoothness (FLCI)    -> results/hd_sd_*.csv
# Optional validation against the R README example (needs EHEC_DTA=path/to/ehec.dta):
# python bench.py && python bench2.py

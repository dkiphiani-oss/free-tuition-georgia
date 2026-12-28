# Replication package: Free Tuition, Rationed Seats

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25713774.svg)](https://doi.org/10.5281/zenodo.25713774)

**Paper:** *Free Tuition, Rationed Seats: Demand and Allocation after Georgia's 2026 Reform*
**Author:** Davit Kiphiani, Georgian National University - SEU
**Repository:** https://github.com/dkiphiani-oss/free-tuition-georgia
**Archived version:** Zenodo, https://doi.org/10.5281/zenodo.25713774

The repository has three parts:

- the Python code behind every table, figure and number in the paper;
- the aggregate output files that the tables and figures are drawn from;
- the script that draws Figures 1–3.

It contains no individual records.

---

## 1. Data availability statement

### 1.1 NAEC administrative records (confidential, not included)

The analysis uses the administrative records of the Unified National Examinations for 2019–2026. The records are held by the National Assessment and Examinations Center of Georgia (NAEC, https://naec.ge).

The records contain personal data: pseudonymous applicant keys, dates of birth, sex and municipality of registration. Georgian personal-data law and the data-use agreement with NAEC forbid redistributing them.

**How to obtain the data.** Send a written request to NAEC that describes the research purpose and asks for the extracts listed in §1.3.

- Access is granted under a data-use agreement.
- The author will help researchers request the same extracts but cannot share them.

**Rights.** The author had legitimate access to the data under the agreement above. Only aggregate results are published in `results/`.

### 1.2 Public sources

| Source | Use | Access |
|---|---|---|
| Law of Georgia on Higher Education, as amended by Laws No. 1198 and No. 1354 | institutional setting | https://matsne.gov.ge |
| Government Decree No. 359 (30 July 2026), as amended by Decree No. 563 (25 November 2026) | normative cost per student | https://matsne.gov.ge |
| `ehec` data (Medicaid expansion example used in the HonestDiD R package README) | validation of the HonestDiD port only (`bench.py`) | linked from the HonestDiD README, https://github.com/asheshrambachan/HonestDiD |

### 1.3 Expected NAEC files

Place the extracts in `data/naec/`, or point the environment variable `NAEC_DATA` at the folder that holds them (with a trailing `/`). The scripts expect these file names:

| File | Content |
|---|---|
| `Dim_Applicant.csv` | applicant key, sex, age, age-outlier flag, municipality of registration |
| `Dim_Program.csv` | programme key, university key, programme name, annual fee |
| `Dim_University.csv` | university key, name, legal form |
| `Dim_Subject.csv` | subject codes and names |
| `Fact_Results.csv` | applicant key, subject code, scaled score |
| `Fact_Choices.csv` | applicant key, programme key, priority |
| `Fact_Enrollment.csv` | applicant key, programme key, grant share (0, 50, 70, 100) |
| `Fact_ProgramSeats.csv` | programme key, seats by subject quota |
| `University_Contacts.xlsx` | NAEC list of universities with addresses (used to recover each university's city) |

The applicant key starts with the four-digit year. Every script relies on this.

### 1.4 Sample restrictions

Excluded throughout:

- colleges;
- higher education institutions founded by the Patriarchate;
- "1+4" programmes (the Georgian-language preparatory year for ethnic minorities).

The exclusions are applied in `build.py`.

---

## 2. Computational requirements

### 2.1 Software

Tested with Python 3.13 on Linux. The package versions are pinned in `requirements.txt`:

| Package | Version |
|---|---|
| pandas | 3.0.5 |
| numpy | 2.5.3 |
| pyfixest | 0.70.1 |
| scipy | 1.18.1 |
| openpyxl | 3.1.5 |
| matplotlib | 3.11.2 (figures only) |

The Rambachan–Roth sensitivity analysis (Table 6) runs in a **separate** environment, `requirements-honestdid.txt`, because the Python port of HonestDiD needs torch and cvxpy:

| Package | Version |
|---|---|
| honestdid | 0.1.1 |
| torch | 2.15.0 |
| cvxpy | 1.9.4 |
| numpy | 2.5.5 |
| pandas | 3.1.2 |

### 2.2 Hardware and run time

- **Hardware:** the package was run on a 2-core Linux machine with 8 GB of RAM and no GPU.
- **Timed steps:** steps 1–2 and 6 take about 1.5 minutes; steps 8–9 take under 1 minute.
- **Untimed steps:** the deferred-acceptance simulations (step 5) and the randomisation inference (`ri.py`, 5,000 permutations) take considerably longer and were not timed.

### 2.3 Random seeds

| Procedure | Seed |
|---|---|
| Simulation tie-breaks | 0 |
| Subsampling (simulation validation) | 11 |
| Split-sample grant cut-offs | 7 |
| Wild cluster bootstrap (999 replications) | 1 |
| Randomisation inference (5,000 permutations) | 2026 |

---

## 3. Instructions

```bash
git clone https://github.com/dkiphiani-oss/free-tuition-georgia.git
cd free-tuition-georgia
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export NAEC_DATA=/path/to/naec/extracts/   # or copy the files into data/naec/
bash run_all.sh                            # steps 1–11, run from the repository root
bash run_honestdid.sh                      # Table 6, separate environment
python figures/make_figs.py                # Figures 1–3 from results/
```

- **Working directory.** Every script runs from `code/`; `run_all.sh` changes into it.
- **Intermediate files.** Applicant-level files (`*.pkl`, `*.npz`) are written to `code/`. They are ignored by git and must never be committed. They hold pseudonymous individual records.
- **Outputs.** Aggregate outputs go to `results/`.
- **Script structure.** Several scripts reuse earlier ones through `exec(open(...).read())`. They must be run from `code/`, in the order below.
- **Console output.** Some numbers in the paper are printed to the console rather than saved to a file. `results/additional_checks.txt` collects those console results.

### 3.1 Order of execution and link to the paper

| Step | Script(s) | Main outputs | Used for |
|---|---|---|---|
| 1 | `build.py` (calls `field.py`) | in-memory tables; aggregate JSON files in `code/out/` | everything |
| 2 | `app.py`, `es2.py`, `es3.py` | `apps.pkl` → `apps3.pkl`; `results/es_results.csv` | §§5–6, Table 1, Figure 1 |
| 3 | `rob.py`, `idn.py`, `hd_prep.py`, `ri.py` | `results/robust.csv`, `results/hd_betahat.csv`, `results/hd_sigma_*.csv`, `results/ri_*.csv` | §7, Tables 5–6 |
| 4 | `conc.py`, `conc2.py` | console (see `additional_checks.txt`) | §7, Table 7 |
| 5 | `sim.py`, `sim_val.py`, `sim3.py`, `cf.py`, `cf2.py`, `cf3.py`, `cf4.py`, `sim2.py`, `sim4.py`, `chk6.py`, `chk7.py` | `results/sim_results.csv` (written by `cf.py`, overwritten by `cf2.py`), `results/sim_resid.csv`, `results/sim_full.csv`, `results/sim_subsample.csv` | §6.2, Table 2 |
| 6 | `h3est.py` | `apps4.pkl` | §6.3 |
| 7 | `h4est.py`, `geo.py` | `results/table4_geography.csv`; permutation and leave-one-out results (console) | §6.4, Table 4 |
| 8 | `rd.py`, `rd2.py`, `rds.py`, `rds2.py`, `rds3.py`, then `table_outputs.py` | `apps5.pkl`, `apps5b.pkl`; `results/table3_costs.csv`, `results/figure2_subsidy_shares.csv`, `results/figure3_rd_bins.csv` | §6.3, §8, Appendix C, Table 3, Figures 2–3 |
| 9 | `ri_shift.py`, `mech.py`, `mech_es.py` | `results/mech.csv` | §8, Table 8 |
| 10 | `did.py`, `es.py` | `panel.pkl` | Appendix D |
| 11 | `desc.py` | `results/table_descriptives.csv`, `results/sample_flow.csv`, `results/composition_by_dose.csv`, `results/nonplacement_zero_dose.csv` | §6.2, Tables A2–A4 |
| HD | `hd_patch.py`, `hd_run2.py`, `hd_run3.py`, `bench.py`, `bench2.py` (honestdid environment) | `results/hd_rm_*.csv`, `results/hd_sd_*.csv` | §7, Table 6 |
| Fig. | `figures/make_figs.py` | `figures/Figure1–3.pdf/.png` | Figures 1–3 |

### 3.2 Rambachan–Roth sensitivity analysis

Table 6 uses `honestdid` 0.1.1, a Python port of the R package HonestDiD (https://github.com/anzonyquispe/honestdid).

- **numpy 2 fix.** Under numpy ≥ 2, `float()` on 1×1 arrays raises an error. `hd_patch.py` replaces those calls with a scalar-safe helper. Run it once after installing.
- **Validation.** `bench.py` and `bench2.py` rerun the official README example of the R package on the Mixtape `ehec` data. Set `EHEC_DTA` to the path of `ehec.dta`. The port reproduces the R intervals to within 0.002:

  | | Python port | R README |
  |---|---|---|
  | Relative magnitudes, M̄ = 0.5, 1, 1.5, 2 | [0.0240, 0.0669], [0.0170, 0.0720], [0.0086, 0.0793], [−0.0006, 0.0881] | [0.0241, 0.0673], [0.0171, 0.0720], [0.00859, 0.0796], [−0.00107, 0.0883] |

- **Rerunning in R.** `results/hd_betahat.csv` and `results/hd_sigma_*.csv` hold the event-study coefficients and their covariance. Coefficients are in percentage points, ordered 2019–2024 and 2026, with 2025 as the reference year. These files are enough to rerun the analysis with the official R package, without the confidential data:

  ```r
  library(HonestDiD)
  b <- read.csv("results/hd_betahat.csv")$fpriv_b
  V <- as.matrix(read.csv("results/hd_sigma_fpriv.csv"))
  createSensitivityResults_relativeMagnitudes(b, V, numPrePeriods = 6, numPostPeriods = 1)
  ```

---

## 4. Contents of `results/`

All files are aggregates: coefficients, group means and cell counts. The smallest cell is 337 applicants.

| File | Content |
|---|---|
| `es_results.csv` | event-study coefficients (dose × year, reference 2025); outcomes `fpriv` first choice private, `priv` placed in private, `ne` not placed; units are shares per GEL 1,000 |
| `robust.csv` | alternative specifications and wild bootstrap p-values (Table 5) |
| `hd_betahat.csv`, `hd_sigma_*.csv` | inputs to HonestDiD |
| `hd_rm_*.csv`, `hd_sd_*.csv` | relative-magnitude and smoothness confidence sets (Table 6) |
| `ri_*.csv` | randomisation-inference draws (5,000 permutations of percentile doses) |
| `sim_*.csv` | deferred-acceptance simulations and validation (Table 2) |
| `table3_costs.csv` | family and state cost per placed student by dose group (Table 3) |
| `table4_geography.csv` | geographic heterogeneity (Table 4) |
| `mech.csv` | grant versus access within score cells (Table 8) |
| `figure2_subsidy_shares.csv` | each score decile's share of the state tuition subsidy, 2025 and 2026 (Figure 2) |
| `figure3_rd_bins.csv` | private placement and grant holding in 3-point bins around the reconstructed cut-off (Figure 3) |
| `table_descriptives.csv`, `sample_flow.csv`, `composition_by_dose.csv`, `nonplacement_zero_dose.csv` | descriptive tables (Appendix A) |
| `additional_checks.txt` | results printed to the console (dose bins, placebo years, concurrent changes) |

---

## 5. Licence and citation

- **Code:** MIT licence (`LICENSE`).
- **Aggregate results and figures:** CC BY 4.0.
- **NAEC records:** not covered by these licences and not distributed.

Please cite the paper and this repository. See `CITATION.cff`.

> Kiphiani, D. (2026). *Replication package: Free tuition, rationed seats* [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25713774

## 6. Use of AI tools

The analysis code was developed with the help of Claude (Anthropic). The author reviewed all code. As a check on the refactored paths, the published scripts were rerun on the original extracts: `es_results.csv`, `table3_costs.csv`, `figure2_subsidy_shares.csv`, `figure3_rd_bins.csv` and `mech.csv` came out byte-identical to the files reported in the paper.

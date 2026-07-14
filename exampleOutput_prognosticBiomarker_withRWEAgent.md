# Poor-prognosis genomic biomarkers in HR+/HER2− metastatic breast cancer

**Analysis type:** hypothesis-generating association study on real-world clinicogenomic data.
**Question:** which somatic genomic alterations are associated with worse overall survival (OS) in hormone-receptor-positive, HER2-negative metastatic breast cancer?

---

## 1. Data source

- **Cohort:** *Breast Cancer (MSK, Cancer Cell 2018)* — Razavi et al., cBioPortal study `breast_msk_2018`. 1,756 patients with tumor/normal targeted panel sequencing (MSK-IMPACT) performed during routine clinical care at Memorial Sloan Kettering.
- **Access:** cBioPortal public REST API (`https://www.cbioportal.org/api`) — patient- and sample-level clinical attributes, the `MUTATION_EXTENDED` (MAF) profile, and the `DISCRETE` (GISTIC-style) copy-number profile. Pulled directly; no local datahub file was used.
- **Nature of the data:** this is hospital data collected for **patient care, not for this question**. Consequences carried through the analysis: the gene panel covers only a few hundred cancer genes (not the whole genome/exome); tumors were sequenced at heterogeneous points in each patient's course; receptor status and metastatic status come from clinical/registry fields rather than a single uniform criterion.

## 2. Cohort definition (attrition)

| Step | N | Excluded |
|---|---|---|
| MSK breast cohort | 1,756 | — |
| HR-positive (ER and/or PR+) | 1,530 | 226 HR− |
| HR+ / HER2-negative | 1,365 | 165 HER2+ |
| Documented metastatic disease | 949 | 416 no metastatic disease at follow-up |
| Evaluable OS after time-zero construction | **945** | 4 (entry ≥ exit under delayed entry) |

- **Receptor status:** `OVERALL_RECEPTOR_STATUS_PATIENT == "HR+/HER2-"`.
- **Metastatic definition (user-selected, "Definition A"):** metastatic disease documented at last follow-up (`METASTATIC_DZ_FUP == "Yes"`), i.e. distant recurrence or de novo stage IV. Of the final 945: **195 de novo stage IV**, **750 recurrent** metastatic.
- **One sample per patient:** metastatic-site biopsy preferred over primary when both existed → 673 metastatic-tissue, 272 primary-tissue biopsies.

## 3. Time-zero and the survival clock (the key design decision)

The dataset's `OS_MONTHS` is measured **from initial diagnosis**, but tumors are sequenced later — a median of ~4.6 months after diagnosis and **>2 years later for 41% of samples**. Counting survival from diagnosis gives patients an interval in which they could not have died (they had to survive to be biopsied/sequenced) — a **head-start ("immortal-time") bias** that can manufacture spurious biomarker associations.

**Chosen anchor (user decision): time zero = date of metastatic diagnosis.** This is the clinically standard prognostic clock for metastatic breast cancer.

- Survival-from-metastasis = `OS_MONTHS − (metastatic-recurrence date − diagnosis date)`, reconstructed from the de-identified date-offset fields (`INVASIVE_CARCINOMA_DX_TIME`, `METASTATIC_RECURRENCE_TIME_MONTHS`). Note: `METASTATIC_RECURRENCE_TIME_MONTHS` is actually a masked calendar-date offset, not an interval — the interval is the difference from the diagnosis-date offset. Resulting survival-from-metastasis: median **27.3 months** (clinically plausible), no negative values, de novo cases correctly ≈0.
- **Delayed entry (left truncation):** because ~30% of tumors are sequenced *after* metastatic diagnosis, each patient enters the risk set at their sequencing date rather than at time zero. This preserves the metastatic-diagnosis anchor while removing the head-start bias: a patient contributes person-time (and can be counted as an event) only from the moment their biomarker is actually known. 405 patients had a non-zero entry delay (median 15 months); 4 patients whose sequencing followed their last follow-up were dropped.

## 4. Genomic feature matrices

- **Mutations:** binary per gene — 1 if the sample carried ≥1 non-silent somatic mutation (missense, nonsense, frameshift, splice-site, in-frame indel, translation-start; silent/UTR/flank/intron/RNA excluded).
- **Copy number:** high-level events only — amplification (GISTIC +2) and deep/homozygous deletion (−2); shallow gains/losses excluded. Amplifications and deletions treated as separate features (opposite biology).
- **Prevalence filter:** features altered in **≥3%** of the cohort (≥28 patients) retained → **48 candidate alterations** tested.

## 5. Statistical analysis

- **Univariable:** left-truncated Cox proportional-hazards model per alteration (`lifelines` `CoxPHFitter`, `entry_col` = sequencing-date delay, `duration_col` = survival-from-metastasis, `event_col` = death). Log-rank test reported alongside for reference.
- **Multiple testing:** Benjamini-Hochberg FDR across all 48 features.
- **Multivariable:** joint Cox model of the seven nominally significant biomarkers (p<0.05) adjusted for **age at metastasis, de novo vs recurrent status, and biopsy site** (metastatic vs primary tissue). Model concordance = 0.673.

## 6. Results

**Strongest, FDR-significant, and independent poor-prognosis biomarker:**
- ***TP53* mutation** (28.8% prevalence): univariable HR **2.66** (95% CI 2.07–3.42, FDR < 0.001); adjusted HR **2.39** (1.84–3.10, p<0.001). Median OS-from-metastasis **29.8 vs 61.1 months** (altered vs wild-type).

**Independent in the multivariable model (nominal significance):**
- ***FGFR1* amplification** (14.7%): adjusted HR **1.44** (1.04–2.01, p=0.030). Median 34.8 vs 53.2 months.

**Protective (better prognosis), independent:**
- ***GATA3* mutation** (18.0%): adjusted HR **0.63** (0.42–0.94, p=0.023); univariable FDR = 0.054.
- ***TBX3* mutation** (5.8%): adjusted HR **0.41** (0.20–0.84, p=0.015).

**Nominal univariable only, attenuated after adjustment (hypotheses):** *BRCA2* mutation (HR 1.88), *FAT1* mutation (HR 1.67), *NBN* amplification (HR 1.71).

Full ranked results for all 48 features (HR, 95% CI, univariable p, BH-FDR, log-rank p, multivariable HR/p) are in `biomarker_survival_ranked.csv`.

## 7. Limitations (association, not causation)

1. **Single-cohort, retrospective, real-world data** — findings are hypothesis-generating and require external validation (e.g. METABRIC, MSK 2025, or a prospective cohort).
2. **Targeted panel** — only ~400 cancer genes are assayed; genome-wide biomarkers cannot be assessed, and prevalence reflects panel content.
3. **Only *TP53* survives genome-wide FDR correction.** *GATA3*, *FGFR1* amp, and *TBX3* are nominally significant / independent but do not clear FDR<0.05; treat as leads.
4. **Treatment not modeled** — OS in metastatic breast cancer is heavily shaped by lines of endocrine/CDK4/6/targeted therapy, which are not captured here. Associations may partly reflect treatment patterns rather than tumor biology (confounding by indication).
5. **Time-zero reconstruction** relies on de-identified date offsets; a small number of records with ambiguous timing were handled by delayed entry / exclusion.
6. **Sequencing-based selection** — patients had to reach a biopsy to enter; the delayed-entry design mitigates but cannot fully eliminate selection effects.
7. **No adjustment for multiple comparisons in the multivariable model** beyond the univariable FDR; the multivariable step is confirmatory of independence, not a fresh discovery screen.

## 8. Files

- `biomarker_survival_ranked.csv` — ranked results table, all 48 tested alterations.
- `fig_forest.png` — forest plot of adjusted (multivariable) hazard ratios.
- `fig_km_panels.png` — Kaplan-Meier curves (altered vs wild-type) for TP53, GATA3, FGFR1 amp, TBX3.
- `fig_attrition.png`, `fig_metdef.png`, `fig_tz_flawed.png`, `fig_tz_aligned.png` — study-design figures (cohort attrition, metastatic-definition options, time-zero contrast).
- Checkpoints: `cohort.parquet`, `mut_matrix.parquet`, `amp_matrix.parquet`, `ddel_matrix.parquet`.

**Reporting alignment:** STROBE / RECORD (observational routinely-collected data). Every conclusion is an **association**, not a causal effect.

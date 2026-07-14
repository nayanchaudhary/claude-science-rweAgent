# Poor-prognosis mutation biomarkers in HR+ metastatic breast cancer

## Summary

Across 49 recurrently mutated genes tested against overall survival in 1,091 hormone-receptor-positive (HR+) metastatic breast cancer patients, **somatic *TP53* mutation is the only genomic biomarker that survives multiple-testing correction as a marker of poor prognosis** (hazard ratio 2.10, 95% CI 1.66–2.66; FDR-adjusted p = 2.9×10⁻⁸). The association is large, highly significant, and robust to adjustment for age, HER2 status, and menopausal status, and it reproduces in the metastasis-biopsy-only subset. Two additional genes — *RICTOR* and *ARID2* — show consistent but weaker poor-prognosis signals that do not pass FDR. Mutations in *GATA3* and *TBX3* are associated with **better** survival.

## Cohort and data source

- **Study:** Breast Cancer (MSK, Cancer Cell 2018) — cBioPortal study `breast_msk_2018`, the Razavi et al. genomic landscape of hormone-resistant / advanced breast cancer, profiled by the MSK-IMPACT targeted panel.
- **Patient set:** HR+ (patient-level `OVERALL_HR_STATUS = Positive`) with documented metastatic disease (`METASTATIC_DZ_FUP = Yes`) and non-missing overall-survival endpoints.
- **Cohort size:** **1,091 patients**, **292 deaths** (events). 142 patients (13%) were HER2-positive; the remainder HER2-negative.
- **Survival clock:** Overall survival is recorded **from initial diagnosis** (cBioPortal `OS_MONTHS` definition), so Kaplan-Meier medians below are months from diagnosis. Cohort-wide median OS is **≈231 months** (95% CI 198–265) from diagnosis, reflecting a population with substantial pre-metastatic survival.

## Methods

1. **Mutation matrix.** Non-silent somatic mutations were collapsed to patient level (a patient is "mutant" for a gene if any sequenced tumor carries a non-silent mutation in it). Genes mutated in **≥ 20 patients (~1.8%)** were carried forward — **49 genes** — a threshold chosen to keep each Cox estimate stable while including established drivers (e.g. *RB1*, *ERBB3*, *NOTCH1*) rather than a hand-picked panel.
2. **Univariate screen.** For each gene, a Cox proportional-hazards model of overall survival on mutation status (mutant vs wild-type), plus a log-rank test. Hazard ratio, 95% CI, and p-value recorded.
3. **Multiple-testing correction.** Benjamini-Hochberg FDR across all 49 genes; significance called at FDR < 0.05.
4. **Multivariable sensitivity.** Top candidates re-fit adjusting for age at diagnosis, HER2 status, and menopausal status.
5. **Subset sensitivity.** The screen was repeated restricted to patients with a sequenced **metastasis** biopsy (n = 784, 206 events) to check that signals are not driven by primary-tumor-only cases.

Analysis used `lifelines` (Cox PH, Kaplan-Meier, log-rank) and `statsmodels` (BH-FDR).

## Results

### Ranked findings

| Gene | Prevalence | HR (univariate) | 95% CI | FDR | Median OS, mut vs WT (mo) | Direction |
|------|-----------:|----------------:|:------:|:---:|:-------------------------:|-----------|
| **TP53** | 31.5% | **2.10** | 1.66–2.66 | **2.9×10⁻⁸** | **123 vs 265** | **Poor prognosis** |
| GATA3 | 18.1% | 0.61 | 0.43–0.85 | 0.096 | 265 vs 204 | Favorable |
| TBX3 | 5.9% | 0.42 | 0.22–0.82 | 0.174 | NR vs 206 | Favorable |
| RICTOR | 1.8% | 1.86 | 0.99–3.50 | 0.497 | 93 vs 233 | Poor (candidate) |
| ARID2 | 2.8% | 1.69 | 0.99–2.90 | 0.497 | 128 vs 233 | Poor (candidate) |

Median OS is the Kaplan-Meier median in months **from diagnosis**; "NR" = not reached (survival curve stays above 50% within follow-up). Full results for all 49 genes — including HR CIs, raw/log-rank p, adjusted HR, and median OS with 95% CIs for both arms — are in `hrpos_mbc_mutation_prognosis_ranked.csv`.

### Median time-to-event

For the FDR-significant biomarker, the difference in median overall survival is large: *TP53*-mutant patients reach a median OS of **123 months (95% CI 102–157)** vs **265 months (231–306)** for wild-type — a ~142-month (≈12-year) shortening measured from diagnosis, consistent with the HR of 2.10. The candidate genes show similar gaps (*RICTOR* 93 vs 233 mo; *ARID2* 128 vs 233 mo), and the favorable genes reverse it (*GATA3*-mutant median 265 vs 204 mo; *TBX3*-mutant not reached vs 206 mo).

### TP53 — the primary biomarker

*TP53* mutation (present in ~32% of the cohort) roughly **doubles the hazard of death** (HR 2.10). The effect is essentially unchanged after adjustment for age, HER2, and menopausal status (adjusted HR 2.12) and is stronger still in the metastasis-biopsy subset (HR 2.32, p = 2.8×10⁻⁹). The Kaplan-Meier curves separate progressively and the mutant median is roughly half the wild-type median (123 vs 265 months from diagnosis). This is biologically coherent: *TP53* loss is a well-established marker of aggressive, endocrine-resistant, genomically unstable HR+ disease.

### Secondary (candidate) poor-prognosis genes

*RICTOR* and *ARID2* mutations both point toward worse survival with adjusted HRs near 2.0 and 1.7, reaching nominal significance only after covariate adjustment. Both are rare (< 3% prevalence, so ~10–14 deaths among mutants) and **do not pass FDR** — they are hypothesis-generating leads, not confirmed biomarkers.

### Favorable-prognosis genes

*GATA3* and *TBX3* mutations associate with **better** overall survival (HR 0.61 and 0.42). These are luminal-lineage transcription factors, consistent with a more indolent, well-differentiated HR+ phenotype. They did not pass the FDR<0.05 threshold for the discovery screen but are directionally stable under adjustment.

## Caveats and limitations

- **Observational / retrospective.** These are associations in a single-institution clinicogenomic cohort, not causal or validated prognostic biomarkers. External validation (e.g. METABRIC, MSK 2025, or a prospective cohort) is needed before clinical use.
- **Targeted panel.** MSK-IMPACT sequences a few hundred genes; genes off-panel or below the ≥20-patient prevalence floor were not tested, and copy-number/structural events were excluded by design (this analysis covers **mutations only**, per the requested scope).
- **Survival clock and treatment.** OS is measured from **initial diagnosis** (not from metastasis or sequencing), so the medians reflect total disease course including the pre-metastatic period; lead-time and left-truncation relative to the metastatic diagnosis are not modeled. The cohort also spans heterogeneous prior/subsequent therapies (endocrine, CDK4/6 inhibitors, chemotherapy) that are not modeled here; treatment is a likely confounder and effect-modifier.
- **Cohort definition.** "Metastatic" was defined as documented metastatic disease at follow-up; a sensitivity analysis restricted to sequenced metastatic biopsies gave concordant results.
- **Multiplicity.** With 49 genes tested, only TP53 clears FDR — the rare-gene candidates should be read as leads.

## Files

- `hrpos_mbc_mutation_prognosis_ranked.csv` — all 49 genes ranked, with prevalence, HR, 95% CI, raw p, log-rank p, FDR, adjusted HR, and median OS (mutant and wild-type, with 95% CIs).
- `km_TP53.png` — Kaplan-Meier curve for the primary biomarker.
- `km_panel_top_biomarkers.png` — 4-panel KM figure (TP53, RICTOR, GATA3, TBX3).
- `analysis_cohort.csv`, `mutation_matrix_full.csv` — analysis-ready checkpoints.

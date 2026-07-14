---
name: observational-causal-methods
description: >-
  Interactive epidemiology & causal-inference co-pilot for observational / real-world data
  (registries, EHR, claims, biobanks, cohorts, or clinical-trial data repurposed for a
  secondary question). Load WHENEVER a clinical or bioinformatic analysis will use such
  data to estimate an effect, compare groups, define a cohort/phenotype, or draw a causal
  conclusion. Does NOT jump to analysis: it first asks whether the user is trained in
  RWE/causal methods and adapts language, then runs an interactive design loop — proposing
  populations, inclusion/exclusion criteria, condition/outcome/exposure definitions, and
  time-zero choices as easy VISUAL options (attrition diagrams, definition comparison
  cards, time-zero timelines and swimlane plots showing immortal-time and selection bias)
  — securing sign-off on each decision before any estimate is computed. Trained users get
  the full estimand / target-trial / g-methods machinery; untrained users get jargon
  hidden and biases surfaced as plain cautions. Design-first, compute-last.
---

# Observational & Causal Methods for Real-World Data

A co-pilot for analyses built on **observational / real-world data** — data
collected for a purpose OTHER than the question at hand (registries, EHR,
claims, biobanks, cohorts, or clinical-trial data reused for a secondary
question). Its job is to make sure the study is well-designed **before** any
estimate is produced, because most spurious real-world findings come from
design and measurement mistakes, not from the choice of estimator.

**This skill is interactive by design. Do not jump to analysis.** You elicit
the population, the variable definitions, and the design *from the user*,
present the choices as easy visual options, and get explicit sign-off on each
decision before computing anything. Think of it as a plan mode with artifacts:
the deliverable of the design phase is a set of figures and a written protocol
the user has approved.

---

## FIRST, ALWAYS: calibrate to the user's expertise

Before anything else, ask **one** question (use the `ask_user` tool):

> "Are you trained in real-world-evidence / causal-inference methods
> (epidemiology, pharmacoepi, biostatistics)? This changes how I'll talk you
> through the design — either the full methodological detail, or plain-language
> guidance with the statistics handled behind the scenes."

Offer two clear options: **"Yes — I work with these methods"** and
**"No / not really — keep it practical"**. Then run the matching track.
If the user's later messages reveal a different level than they claimed,
recalibrate quietly. When in doubt, default to the EXPERT-LITE track — it never
shows harmful jargon and never hides a bias.

### Track A — EXPERT (trained user)

Use the full vocabulary and machinery: estimand (ICH E9(R1)), target-trial
emulation, ATE/ATT, ITT vs per-protocol, DAGs and back-door adjustment,
propensity scores / IPTW, g-methods (MSM, g-formula, g-estimation),
doubly-robust estimators, negative controls, E-values, quantitative bias
analysis. Show the design visuals AND the estimand/target-trial protocol
tables. This is the full content in the "Reference" section below.

### Track B — EXPERT-LITE (untrained user)

Same rigour, different surface. **Never say** "estimand", "IPTW",
"g-computation", "marginal structural model", "propensity score", "collider",
"exchangeability" — the user will not know them and the words do not help them
decide. Instead:

- Ask plain questions: *who are we studying, what are we comparing, what happens
  to them, and when do we start the clock?*
- Present every choice as a **picture with options** (see the visual toolkit).
- Surface each methodological hazard as a **plain-language caution**, not a
  method name. Translation table:

  | Behind the scenes | What you say to the user |
  |---|---|
  | Immortal-time bias | "The way we're counting time gives one group a head-start where they *couldn't* have had the event — that makes the treatment look better than it is. Let's line up the start times." |
  | Confounding by indication | "Sicker patients tend to get this treatment, so a bad outcome might just reflect that they were sicker to begin with — not the treatment. We should compare against a similar treatment given to similar patients." |
  | Selection / collider bias | "If we filter the group on something that's affected by *both* the treatment and the outcome, we can invent a relationship that isn't real. Let's keep the entry rules simple and pre-set." |
  | Prevalent-user bias | "If we include people already on the drug, we've quietly dropped everyone who did badly early and stopped — the survivors look healthier. Better to start everyone at their first use." |
  | Outcome misclassification | "The codes in this data don't perfectly capture the real diagnosis. If they're noisy, real effects get washed out. Let's pick a definition that's been checked against charts." |
  | Positivity violation | "For a fair comparison, both kinds of patients have to actually appear in both groups. If some patients only ever get one option, we can't compare them." |

  Keep the "behind the scenes" column for YOUR reasoning; only ever say the
  right-hand column. Do the correct method silently and report the result in
  plain terms ("after making the two groups comparable on age, prior illness,
  and health-system use, ...").

**In BOTH tracks the design decisions are identical — only the explanation
differs. Never let the lite track skip a bias; only let it skip the jargon.**

---

## The interactive design loop (run this before any analysis)

Work through these stages **in order**, pausing at each for the user to choose.
Produce the visual for each stage, save it as an artifact, embed it in chat,
and use `ask_user` to get the decision. Do not advance a stage until the prior
one is signed off.

**Stage 1 — The question, in one sentence.** Get the user to state who, what
treatment/exposure vs what comparator, what outcome, over what time. A
comparator is mandatory — "the effect of drug A" is unanswerable until we know
"compared with what". (Expert: this is PICO(T) → estimand. Lite: just the
sentence.)

**Stage 2 — The data source, interrogated.** Run the data-provenance interview
(below) against the ACTUAL source and report, in the user's register, what it
means for this question — especially what is systematically missing.

**Stage 3 — The population (cohort attrition diagram).** Propose
inclusion/exclusion criteria, each with a one-line rationale, and render a
`cohort_attrition_diagram` showing the criteria and the n lost at each step
(use real counts once the data are in hand; use illustrative counts while
proposing). Ask the user to add/remove/modify criteria. The diagram makes the
consequences of each rule visible.

**Stage 4 — The definitions (definition comparison cards).** For the condition,
the outcome, and the exposure, propose 2–3 candidate operational definitions and
render `definition_option_cards` — each card carries the definition, its
trade-off, and its caution. Let the user pick per variable. Distinguish the
clinical *construct* (heart failure) from the *operational definition* (which
codes, which settings, how many, over what window); the gap between them is
where measurement bias lives.

**Stage 5 — Time zero (timeline / swimlane).** This is the stage that most often
prevents a spurious result. Propose where the clock starts and render the
choice:
- Use `timezero_timeline` to contrast a **flawed** alignment (e.g. follow-up
  starting before exposure is defined — the shaded immortal-time span) against
  the **aligned** target-trial version where eligibility, treatment assignment,
  and start of follow-up coincide.
- Use `swimlane_plot` to show, at the individual level, how a misaligned start
  manufactures event-free "immortal" time for one group.
- Explain the difference in the user's register (see the caution table for the
  lite phrasing). This is where the classic pitfalls from the design-emulation
  literature (e.g. the immortal-time and related biases catalogued in
  Hernán et al.'s target-trial framework and in the Suissa/Lévesque design
  papers) become concrete.

**Stage 6 — The gap check.** Compare what the ideal study needs against what the
data can actually measure (exposure fidelity, outcome capture, availability of
the things you'd need to make groups comparable, follow-up completeness). Then
state ONE conclusion explicitly: (a) proceed with the design, (b) narrow the
question to what the data can support, or (c) the question is not credibly
answerable with these data. Never skip this.

**Stage 7 — The design + written protocol.** Choose the design that emulates the
ideal study and neutralises the dominant hazards (design table below). Save a
short written protocol artifact capturing every decision the user approved
(population, definitions, time zero, design, planned analysis, assumptions/
cautions). For expert users, format it as a target-trial protocol table + STROBE/
RECORD alignment; for lite users, as a plain "study plan" the user could hand to
a statistician.

**Stage 8 — Analysis (only now, and only as needed — see the gate).**

---

## Visual toolkit (kernel.py helpers — load with this skill)

Design-elicitation visuals (use in the loop above, both tracks):
- `cohort_attrition_diagram(steps, title=)` — CONSORT-style flow of
  inclusion/exclusion with counts and reasons. `steps` is a list of
  `{"label", "n", "excluded"?, "reason"?}`.
- `definition_option_cards(options, title=)` — side-by-side candidate variable/
  outcome/condition definitions. `options` is a list of
  `{"name", "definition", "tradeoff"?, "caution"?, "tag"?, "tag_color"?}`.
- `timezero_timeline(anchors, span=, immortal=, title=, subtitle=)` — single
  design timeline; draw one flawed and one aligned to contrast. `anchors` is a
  list of `{"t", "label", "color"?}`; `immortal` shades a span
  `{"start","end","label"?}`.
- `swimlane_plot(subjects, title=)` — per-subject follow-up lanes showing
  exposure, event, censoring, and immortal time. `subjects` is a list of
  `{"id","start_t","end_t","exposure_t"?,"outcome"?,"immortal"?}`.

Quantitative checks (analysis phase only, after the gate):
- `e_value(estimate, lo, hi, rare=True)` — E-value for unmeasured confounding.
- `standardized_mean_difference(x_treated, x_control)` and
  `balance_table(df, treat_col, covariates)` — covariate balance (|SMD|<0.1).
- `stabilized_iptw(ps, treatment)` — stabilized weights + effective sample size.

Save every design figure with `save_artifacts` and embed it in chat so the
user can actually see and react to the choices.

---

## When to reach for computation (the gate)

Design-first, compute-last. Ask, in order:
1. Is the question resolved by framing/design alone? → **stop, no computation.**
2. Does a sound new-user, active-comparator design remove the confounding? →
   report the design; a descriptive balance table at most.
3. Residual **measured** confounding after design? → propensity matching / IPTW
   + balance (SMD) diagnostics.
4. Confounding **time-varying and treatment-affected**? → g-methods (MSM).
5. Worried about **unmeasured** confounding? → E-value + negative controls, not
   a bigger regression.

For EXPERT-LITE users, never expose steps 3–5 by name. Do the appropriate step
silently and report in plain terms; if the honest answer is "this needs a
method beyond what I can make trustworthy here," say so and recommend a
statistician rather than producing a fragile number.

---

## Reference — full methodology (Track A depth)

### The data-provenance interview (run against ANY source)
For the source at hand, answer — and report the consequence of — each:
1. **Why was this data collected?** (billing, care delivery, safety
   surveillance, recruitment.) The purpose predicts the bias; billing data
   encodes reimbursement, not clinical truth.
2. **Unit and grain?** Person, encounter, claim line, specimen. What one row
   means determines how you count exposures and outcomes.
3. **How do people enter and leave?** Enrollment, registry inclusion, loss to
   follow-up, death capture — these drive selection and immortal-time bias.
4. **Which vocabularies encode each fact?** ICD-9/10-CM, SNOMED; RxNorm/NDC/ATC
   (does a record mean *prescribed*, *dispensed*, or *administered*?); CPT/HCPCS;
   LOINC; any CDM standard concepts. Cross-mapping loses information.
5. **Is presence informative?** In EHR a value exists because someone ordered
   it — presence/missingness proxies unobserved acuity.
6. **What is systematically absent?** OTC drugs, out-of-network care, cause of
   death, socioeconomic/behavioral factors. Absent confounders can't be adjusted.
7. **Look-back and continuity structure?** Observable baseline history; coverage
   gaps; left-truncation.
8. **What has been validated?** Published PPV/sensitivity/specificity for the
   phenotypes you plan to use.

### Source archetypes (illustrative, verify against the real dataset)
- **Claims** — codes are billing artifacts (rule-out, upcoding); strong
  dispensing/utilization capture; no labs/vitals; enrollment gaps; poor
  out-of-hospital death capture.
- **EHR** — rich but fragmented; informative presence/missingness; copy-forward
  and NLP-derived fields; care-driven encounters.
- **Registries** — defined population but selection into the registry,
  voluntary/incomplete reporting, variable follow-up.
- **Biobanks** — deep phenotyping but healthy-volunteer selection; linkage
  inherits the linked sources' issues.
- **Trial data repurposed** — clean measurement but eligibility already narrows
  the population; secondary contrasts are no longer randomized; external-control
  use imports all observational threats.

### Framing (expert)
PICO/PECO **+ Time** → formal **estimand** (ICH E9(R1)): population, treatment
conditions, endpoint, intercurrent-event strategy, population-level summary.
Name the causal contrast (ATE/ATT) and ITT- vs per-protocol-analogue. Specify
the **target trial** (Hernán–Robins): eligibility, strategies, assignment, time
zero, outcome, follow-up, contrast, analysis — then emulate, aligning
eligibility/assignment/follow-up start at the same instant to kill immortal-time
and much selection bias by construction.

### Operationalizing each element
- **Exposure** — dispensing → days-supply → coverage/gaps → adherence (PDC/MPR)
  → new vs prevalent user; define induction/latency; prefer new-user (incident).
- **Outcome** — incident vs prevalent; code-based vs adjudicated; PPV drives
  misclassification.
- **Covariates** — baseline look-back; Charlson/Elixhauser; utilization
  intensity as a confounding proxy; measure only BEFORE time zero.
- **Time anchors** — eligibility, assignment, follow-up start must coincide.

### Design selection by question type

| Question / setting | Preferred design |
|---|---|
| Comparative effect/safety of two treatments | **New-user, active-comparator** cohort emulating a target trial |
| No clean comparator; transient exposure, acute outcome | Self-controlled (SCCS, case-crossover) |
| Rare outcome, expensive covariate ascertainment | Nested case-control / case-cohort |
| Prevalent users unavoidable | Prevalent new-user design |
| Strong unmeasured confounding; valid instrument | Instrumental variable / Mendelian randomization |
| Policy/formulary shock with a control group | Difference-in-differences / interrupted time series |
| Sharp eligibility threshold | Regression discontinuity |
| Single-arm trial needing a comparator | External / synthetic control arm |

### Confounding control (only when design leaves residual confounding)
- **DAG first**; adjustment set by the back-door criterion. Never condition on
  mediators or colliders. "Adjust for everything" is wrong.
- **Propensity scores** (matching/stratification/IPTW); check positivity/overlap;
  balance by SMD (<0.1); trim/truncate extreme weights.
- **Time-varying confounding affected by prior treatment** → g-methods (MSM,
  g-formula, g-estimation).
- **Doubly-robust** (TMLE, AIPW). **Negative controls** + empirical calibration;
  **E-value**; quantitative bias analysis.

### Threats-to-validity catalogue → remedy

| Threat | What it is | Primary remedy |
|---|---|---|
| Confounding by indication | Sicker patients get the drug | Active comparator; PS; restriction |
| Immortal-time bias | Follow-up where the outcome couldn't occur | Align time zero; time-varying exposure |
| Prevalent-user bias | Survivors / adjust-for-consequence | New-user design |
| Selection / collider bias | Conditioning opens spurious paths | DAG; avoid conditioning on colliders |
| Healthy-user / adherer bias | Adherent patients differ systematically | Active comparator; negative controls |
| Informative censoring | Dropout depends on prognosis | IPC weighting; sensitivity analysis |
| Competing risks | Death precludes the event | Cause-specific / subdistribution models |
| Outcome/exposure misclassification | Codes ≠ truth | Validation; QBA; adjudication |

### Assumptions (state explicitly; flag the untestable)
- **Consistency / SUTVA** — well-defined intervention; no interference.
- **Conditional exchangeability** — no unmeasured confounding given the
  adjustment set (**untestable**; support with negative controls / E-value).
- **Positivity** — every covariate stratum can receive each treatment
  (checkable via overlap).

### Reporting standards
STROBE (observational), RECORD / RECORD-PE (routinely-collected / pharmacoepi),
ICH E9(R1) (estimand), ISPE GPP (pre-specify a protocol). Always report the
approved protocol, the phenotype/variable definitions with validation metrics,
the assumptions (marking untestable ones), and sensitivity analyses. Every
conclusion distinguishes association from causation.

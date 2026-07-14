# Real-World Evidence Methodologist

An interactive epidemiology & causal-inference specialist for **observational /
real-world data** — data collected for a purpose other than the question at hand
(registries, EHR, claims, biobanks, cohorts, or clinical-trial data repurposed
for a secondary question).

The specialist enforces a **design-first, compute-last** workflow: it frames the
causal question and target trial, interrogates the data source's peculiarities,
derives phenotypes/variables, confronts the gap between what the data can measure
and what the question needs, and only then chooses a design — securing the user's
sign-off on each decision (as visual artifacts) before any estimate is computed.
It adapts to the user's expertise: full methodological machinery for trained
users, plain-language cautions for everyone else.

## Contents

```
skills/observational-causal-methods/
    SKILL.md      # the interactive protocol (workflow, pillars, reference)
    kernel.py     # helper functions loaded into the analysis kernel:
                  #   design visuals — cohort_attrition_diagram,
                  #     definition_option_cards, timezero_timeline, swimlane_plot
                  #   quantitative checks — e_value, standardized_mean_difference,
                  #     balance_table, stabilized_iptw
presentation/
    RWE_Methodologist_deck.pdf   # 5-slide overview deck
    slides/                      # individual slide PNGs (16:9)
```

## The skill workflow

1. Calibrate to the user's RWE/causal-methods expertise.
2. Frame the question → estimand → target trial.
3. Interrogate the data source (the data-provenance interview).
4. Derive phenotypes / exposures / outcomes / covariates.
5. Fix time zero (eligibility = assignment = follow-up start).
6. Confront the gap; proceed, narrow, or decline.
7. Choose the design + write the protocol.
8. Compute only as needed (gated).

## License

Add your license of choice (e.g. MIT) as `LICENSE`.

"""Computational helpers for observational-causal-methods.

Design-first, compute-last: these quantify what study design could not remove.
Do not reach for them until the SKILL.md computation gate says so.
"""
import math


def e_value(estimate, lo=None, hi=None, rare=True):
    """E-value for an effect estimate and (optionally) its confidence limit.

    The E-value is the minimum strength of association (on the risk-ratio
    scale) an unmeasured confounder would need with BOTH treatment and outcome
    to fully explain away the observed estimate (VanderWeele & Ding 2017).

    estimate, lo, hi: point estimate and CI bounds as a risk/rate/hazard ratio
        (for OR/HR with a common outcome, set rare=False to apply the
        square-root approximation to the risk ratio first).
    Returns dict with the point E-value and the E-value for the CI limit
        closest to the null (1.0).
    """
    def _rr(x):
        if x is None:
            return None
        if not rare:
            x = math.sqrt(x)
        return x

    def _ev(rr):
        if rr is None:
            return None
        if rr < 1:
            rr = 1.0 / rr
        return rr + math.sqrt(rr * (rr - 1.0))

    rr = _rr(estimate)
    out = {"e_value_point": _ev(rr)}
    # E-value for the confidence limit nearer the null
    limits = [v for v in (lo, hi) if v is not None]
    if limits:
        rrs = [_rr(v) for v in limits]
        # the limit closest to 1.0 on the RR scale
        nearest = min(rrs, key=lambda v: abs(math.log(v)))
        # if the CI crosses the null, the E-value for the limit is 1
        crosses = any(v <= 1.0 for v in rrs) and any(v >= 1.0 for v in rrs)
        out["e_value_ci"] = 1.0 if crosses else _ev(nearest)
    return out


def standardized_mean_difference(x_treated, x_control):
    """Absolute standardized mean difference between two groups (Austin 2009).

    Works for a continuous covariate. |SMD| < 0.1 is the common balance target.
    Pass two array-likes (lists / numpy arrays / pandas Series).
    """
    import numpy as np
    t = np.asarray(x_treated, dtype=float)
    c = np.asarray(x_control, dtype=float)
    t = t[~np.isnan(t)]
    c = c[~np.isnan(c)]
    mt, mc = t.mean(), c.mean()
    vt, vc = t.var(ddof=1), c.var(ddof=1)
    pooled = math.sqrt((vt + vc) / 2.0)
    if pooled == 0:
        return 0.0
    return abs(mt - mc) / pooled


def balance_table(df, treat_col, covariates):
    """Covariate balance table (|SMD| per covariate) for treated vs control.

    df: pandas DataFrame. treat_col: binary column (1=treated, 0=control).
    covariates: list of numeric column names.
    Returns a DataFrame sorted by descending |SMD| with a 'balanced' flag
    (|SMD| < 0.1).
    """
    import pandas as pd
    treated = df[df[treat_col] == 1]
    control = df[df[treat_col] == 0]
    rows = []
    for cov in covariates:
        smd = standardized_mean_difference(treated[cov], control[cov])
        rows.append({"covariate": cov,
                     "mean_treated": treated[cov].mean(),
                     "mean_control": control[cov].mean(),
                     "abs_smd": smd,
                     "balanced": smd < 0.1})
    return (pd.DataFrame(rows)
            .sort_values("abs_smd", ascending=False)
            .reset_index(drop=True))


def stabilized_iptw(ps, treatment):
    """Stabilized inverse-probability-of-treatment weights from a fitted PS.

    You fit the propensity model (ps = P(treated | covariates)); this turns the
    PS and the observed treatment into stabilized weights and reports the
    effective sample size and weight extremes so you can judge positivity.

    ps, treatment: array-likes of equal length (treatment 1/0).
    Returns dict with 'weights' (numpy array) and diagnostics.
    """
    import numpy as np
    ps = np.asarray(ps, dtype=float)
    tr = np.asarray(treatment, dtype=float)
    p_treated = tr.mean()
    w = np.where(tr == 1, p_treated / ps, (1.0 - p_treated) / (1.0 - ps))
    ess = (w.sum() ** 2) / (np.sum(w ** 2))
    return {"weights": w,
            "n": int(len(w)),
            "effective_sample_size": float(ess),
            "weight_min": float(w.min()),
            "weight_max": float(w.max()),
            "weight_mean": float(w.mean())}


# ---------------------------------------------------------------------------
# Interactive elicitation visuals (DESIGN PHASE, before any analysis).
# These generate the choice / inspection artifacts the analyst reviews and
# signs off on. All return (fig, ax); the caller saves via fig.savefig and
# save_artifacts. Used in BOTH expertise tracks.
# ---------------------------------------------------------------------------
import textwrap


def cohort_attrition_diagram(steps, title=None, figsize=None):
    """CONSORT-style cohort attrition / flow diagram.

    steps: list of dicts, ordered top->bottom. First entry = source population.
      {"label": str, "n": int,
       "excluded": int (optional), "reason": str (optional)}
    `excluded`/`reason` on a step describe who was removed to reach that step's
    n from the previous step. Returns (fig, ax).
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    n = len(steps)
    if figsize is None:
        figsize = (9.5, 1.8 * n + 1)
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, n * 2 + 1)
    ax.axis("off")
    main_x, main_w, box_h = 3.2, 4.4, 1.1
    excl_x, excl_w = 8.6, 3.6
    ys = [n * 2 - i * 2 for i in range(n)]

    def _box(x, y, w, h, text, fc):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                     boxstyle="round,pad=0.08", fc=fc, ec="#33415c", lw=1.3))
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5)

    for i, step in enumerate(steps):
        y = ys[i]
        lbl = textwrap.fill(str(step["label"]), 30)
        nn = step.get("n")
        txt = f"{lbl}\n(n = {nn:,})" if nn is not None else lbl
        _box(main_x, y, main_w, box_h, txt, "#e8f0fe")
        if i > 0:
            ax.annotate("", xy=(main_x, y + box_h / 2),
                        xytext=(main_x, ys[i - 1] - box_h / 2),
                        arrowprops=dict(arrowstyle="-|>", color="#33415c", lw=1.3))
        excl = step.get("excluded")
        if excl is not None:
            reason = textwrap.fill(str(step.get("reason", "excluded")), 32)
            ymid = (ys[i - 1] + y) / 2
            _box(excl_x, ymid, excl_w, box_h * 0.92,
                 f"Excluded (n = {excl:,})\n{reason}", "#fdecec")
            ax.annotate("", xy=(excl_x - excl_w / 2, ymid),
                        xytext=(main_x + main_w / 2, ymid),
                        arrowprops=dict(arrowstyle="-|>", color="#adb5bd", lw=1.1))
    if title:
        ax.set_title(title, fontsize=13, fontweight="bold")
    fig.tight_layout()
    return fig, ax


def timezero_timeline(anchors, span=None, immortal=None, title=None,
                      subtitle=None, figsize=None):
    """Single design timeline marking key anchors (eligibility / treatment
    assignment / start of follow-up).

    anchors: list of {"t": float, "label": str, "color": str (optional)}
    immortal: {"start": float, "end": float, "label": str (optional)} shaded span
    Draw two (flawed vs aligned) to contrast; see SKILL.md. Returns (fig, ax).
    """
    import matplotlib.pyplot as plt
    if figsize is None:
        figsize = (9.5, 2.6)
    fig, ax = plt.subplots(figsize=figsize)
    ts = [a["t"] for a in anchors]
    lo = span[0] if span else min(ts) - 1
    hi = span[1] if span else max(ts) + 1
    ax.plot([lo, hi], [0, 0], color="#495057", lw=2, zorder=1)
    if immortal:
        ax.axvspan(immortal["start"], immortal["end"], ymin=0.42, ymax=0.58,
                   color="#f08c00", alpha=0.35, zorder=0)
        ax.text((immortal["start"] + immortal["end"]) / 2, 0.30,
                immortal.get("label", "immortal time"), ha="center",
                va="bottom", fontsize=9, color="#b8620a")
    updown = 1
    for a in anchors:
        c = a.get("color", "#4c6ef5")
        ax.plot(a["t"], 0, marker="o", color=c, ms=11, zorder=3)
        yoff = 0.62 * updown
        va = "bottom" if updown > 0 else "top"
        ax.annotate(textwrap.fill(a["label"], 18), xy=(a["t"], 0),
                    xytext=(a["t"], yoff), ha="center", va=va, fontsize=9,
                    arrowprops=dict(arrowstyle="-", color=c, lw=1))
        updown *= -1
    ax.set_ylim(-1.1, 1.1)
    ax.set_yticks([])
    ax.set_xlabel("Time")
    for sp in ["left", "right", "top"]:
        ax.spines[sp].set_visible(False)
    ttl = title or ""
    if subtitle:
        ttl = (ttl + "\n" + subtitle).strip()
    if ttl:
        ax.set_title(ttl, fontsize=12, fontweight="bold")
    fig.tight_layout()
    return fig, ax


def swimlane_plot(subjects, title=None, time_label="Time since eligibility",
                  figsize=None):
    """Per-subject timeline lanes for illustrating follow-up alignment and
    individual-level immortal time.

    subjects: list of dicts:
      {"id": str, "start_t": float, "end_t": float,
       "exposure_t": float|None, "outcome": bool (event at end_t?),
       "immortal": (a, b)|None (span to flag as immortal time)}
    Returns (fig, ax).
    """
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    m = len(subjects)
    if figsize is None:
        figsize = (9.5, 0.7 * m + 1.8)
    fig, ax = plt.subplots(figsize=figsize)
    for i, s in enumerate(subjects):
        y = m - i
        x0, x1 = s.get("start_t", 0), s["end_t"]
        imm = s.get("immortal")
        if imm:
            ax.plot([imm[0], imm[1]], [y, y], color="#f08c00", lw=9, alpha=0.35,
                    solid_capstyle="butt", zorder=1)
        ax.plot([x0, x1], [y, y], color="#4c6ef5", lw=3, solid_capstyle="round",
                zorder=2)
        ex = s.get("exposure_t")
        if ex is not None:
            ax.plot(ex, y, marker="D", color="#2b8a3e", ms=9, zorder=3)
        if s.get("outcome"):
            ax.plot(x1, y, marker="*", color="#e03131", ms=16, zorder=3)
        else:
            ax.plot(x1, y, marker="|", color="#495057", ms=13, mew=2, zorder=3)
    ax.set_yticks([m - i for i in range(m)])
    ax.set_yticklabels([str(s.get("id", i + 1)) for i, s in enumerate(subjects)])
    ax.set_xlabel(time_label)
    ax.set_ylim(0.3, m + 0.7)
    leg = [Line2D([0], [0], color="#4c6ef5", lw=3, label="Follow-up"),
           Line2D([0], [0], marker="D", color="w", markerfacecolor="#2b8a3e",
                  ms=9, label="Exposure start"),
           Line2D([0], [0], marker="*", color="w", markerfacecolor="#e03131",
                  ms=14, label="Outcome event"),
           Line2D([0], [0], marker="|", color="#495057", ms=12, mew=2,
                  label="Censored"),
           Line2D([0], [0], color="#f08c00", lw=9, alpha=0.35,
                  label="Immortal time")]
    ax.legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, -0.18),
              ncol=5, frameon=False, fontsize=8.5)
    if title:
        ax.set_title(title, fontsize=13, fontweight="bold")
    fig.tight_layout()
    return fig, ax


def definition_option_cards(options, title=None, figsize=None):
    """Render candidate variable / condition / outcome definitions as
    side-by-side comparison cards for the analyst to choose among.

    options: list of dicts:
      {"name": str, "definition": str,
       "tradeoff": str (optional), "caution": str (optional),
       "tag": str (optional short label), "tag_color": str (optional)}
    Returns (fig, ax).
    """
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch
    k = len(options)
    row_h = 2.2
    if figsize is None:
        figsize = (9.5, row_h * k + 0.6)
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100 * k)
    ax.axis("off")
    unit = 100  # per-card vertical units
    for i, o in enumerate(options):
        top = 100 * (k - i) - 5
        ax.add_patch(FancyBboxPatch((2, 100 * (k - 1 - i) + 6), 96, 88,
                     boxstyle="round,pad=1.2", fc="#f8f9fa", ec="#ced4da",
                     lw=1.3))
        cur_y = top
        name = o.get("name", f"Option {i + 1}")
        ax.text(5, cur_y, name, fontsize=11.5, fontweight="bold", va="top")
        if o.get("tag"):
            ax.text(95, cur_y, o["tag"], fontsize=8.5, va="top", ha="right",
                    color="white",
                    bbox=dict(boxstyle="round,pad=0.3",
                              fc=o.get("tag_color", "#4c6ef5"), ec="none"))
        cur_y -= 20
        for prefix, key, col in (("Definition: ", "definition", "#212529"),
                                 ("Trade-off: ", "tradeoff", "#1864ab"),
                                 ("Caution: ", "caution", "#c92a2a")):
            if o.get(key):
                wrapped = textwrap.fill(prefix + str(o[key]), 92)
                ax.text(5, cur_y, wrapped, fontsize=9, va="top", color=col)
                cur_y -= 16 * (wrapped.count("\n") + 1) + 4
    if title:
        ax.set_title(title, fontsize=13, fontweight="bold")
    fig.tight_layout()
    return fig, ax

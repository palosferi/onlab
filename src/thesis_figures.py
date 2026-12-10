"""Thesis figures for one Tor Browser collection, from its GPU result files.

Reads figures/metrics_transport_<c>_cells_gpu.json, the budget file next to it
and the R3 _precision.json (from the open-world rerun, metrics_openworld_*, when
there is one), and writes vector PDFs to figures/thesis/:

  <c>_cross_matrix.pdf   train transport (rows) x test transport (columns), accuracy
  <c>_budget.pdf         R1: baseline plus k target traces per site, per target
  <c>_curve.pdf          R4: baseline closed world on n training traces per site
  <c>_precision.pdf      R3: best precision (TPR >= 50%) against the base rate, per arm,
                         with the 95% range its false-positive count allows

Every point is the mean over seeds with its sd as an error bar, except in
the precision figure (see precision_interval). Labels are in
Hungarian, as the thesis is. A figure whose input file is missing is skipped.

    python src/thesis_figures.py --collection tb-main
"""

import argparse
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FIGURES = os.path.join(REPO_ROOT, "figures")

ARMS = ("baseline", "obfs4", "snowflake")
ARM_LABEL = {"baseline": "baseline", "obfs4": "obfs4", "snowflake": "Snowflake"}
# One fixed colour per transport in every figure (categorical slots 1-3, which
# stay apart for colour-blind readers in any pairing).
ARM_COLOR = {"baseline": "#2a78d6", "obfs4": "#eb6834", "snowflake": "#1baf7a"}
ARM_MARKER = {"baseline": "o", "obfs4": "s", "snowflake": "^"}
INK, INK_2, MUTED, GRID = "#0b0b0b", "#52514e", "#898781", "#e1e0d9"
BLUES = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]


def style():
    plt.rcParams.update({
        "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 9,
        "axes.edgecolor": "#c3c2b7", "axes.labelcolor": INK_2, "xtick.color": MUTED,
        "ytick.color": MUTED, "text.color": INK, "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
        "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False,
        "pdf.fonttype": 42, "savefig.bbox": "tight",
    })


def load(name):
    path = os.path.join(FIGURES, name)
    if not os.path.exists(path):
        print(f"  skip: no {name}")
        return None
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def acc(entry):
    return 100 * entry["accuracy_mean"], 100 * entry["accuracy_sd"]


def save(fig, collection, name):
    os.makedirs(os.path.join(FIGURES, "thesis"), exist_ok=True)
    path = os.path.join(FIGURES, "thesis", f"{collection}_{name}.pdf")
    fig.savefig(path)
    plt.close(fig)
    print(f"  wrote {os.path.relpath(path, REPO_ROOT)}")


def cross_matrix(transport, collection):
    m = transport["cross_matrix"]
    vals = np.array([[100 * m[f"{a}->{b}"]["mean"] for b in ARMS] for a in ARMS])
    sds = np.array([[100 * m[f"{a}->{b}"]["sd"] for b in ARMS] for a in ARMS])
    fig, ax = plt.subplots(figsize=(3.6, 3.1))
    cmap = matplotlib.colors.LinearSegmentedColormap.from_list("blues", BLUES)
    im = ax.imshow(vals, cmap=cmap, vmin=0, vmax=100)
    ax.grid(False)
    for i in range(3):
        for j in range(3):
            dark = vals[i, j] > 60
            ax.text(j, i, f"{vals[i, j]:.1f}\n± {sds[i, j]:.1f}".replace(".", ","), ha="center", va="center",
                    fontsize=8.5, color="white" if dark else INK)
    labels = [ARM_LABEL[a] for a in ARMS]
    ax.set_xticks(range(3), labels)
    ax.set_yticks(range(3), labels)
    ax.set_xlabel("teszt transzport")
    ax.set_ylabel("tanító transzport")
    ax.tick_params(length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label("pontosság (%)")
    cb.outline.set_visible(False)
    save(fig, collection, "cross_matrix")


def budget(scen, transport, collection):
    ks = ["0", "1", "3", "5", "10", "all"]
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    x = np.arange(len(ks))
    for target in ("obfs4", "snowflake"):
        keys = [f"budget_baseline_to_{target}_k{k}" for k in ks]
        if not all(k in scen for k in keys):
            continue
        mean, sd = zip(*(acc(scen[k]) for k in keys))
        ax.errorbar(x, mean, yerr=sd, color=ARM_COLOR[target], marker=ARM_MARKER[target],
                    markersize=5, linewidth=2, capsize=3, elinewidth=1,
                    label=f"→ {ARM_LABEL[target]}")
        cw = transport["scenarios"].get(f"closed_world_{target}") if transport else None
        if cw:
            ax.axhline(acc(cw)[0], color=ARM_COLOR[target], linewidth=1, linestyle=":")
    ax.set_xticks(x, ["0\n(zero-shot)", "1", "3", "5", "10", "összes\n(pooled)"])
    ax.set_xlabel("célforgalmi tanító minták oldalanként (k)")
    ax.set_ylabel("pontosság a cél transzporton (%)")
    ax.set_ylim(0, 100)
    ax.legend(loc="lower right", title="baseline + k minta", title_fontsize=8)
    ax.text(0.01, 0.02, "pontozott: a cél transzport zárt világú pontossága",
            transform=ax.transAxes, fontsize=7, color=MUTED)
    save(fig, collection, "budget")


def curve(scen, collection):
    ns = ["5", "10", "15", "20", "all"]
    keys = [f"curve_baseline_n{n}" for n in ns]
    if not all(k in scen for k in keys):
        print("  skip: curve scenarios incomplete")
        return
    mean, sd = zip(*(acc(scen[k]) for k in keys))
    fig, ax = plt.subplots(figsize=(4.0, 2.8))
    x = np.arange(len(ns))
    ax.errorbar(x, mean, yerr=sd, color=ARM_COLOR["baseline"], marker="o", markersize=5,
                linewidth=2, capsize=3, elinewidth=1)
    for xi, m in zip(x, mean):
        ax.annotate(f"{m:.1f}".replace(".", ","), (xi, m), textcoords="offset points", xytext=(0, 12),
                    ha="center", fontsize=7.5, color=INK_2)
    ax.set_xticks(x, ns[:-1] + ["összes"])
    ax.set_xlabel("tanító minták oldalanként (n)")
    ax.set_ylabel("zárt világú pontosság, baseline (%)")
    ax.set_ylim(min(mean) - 15, 100)
    save(fig, collection, "curve")


def precision_interval(entry, b):
    """Precision at base rate b over the seeds pooled, and its 95% interval.

    How many false positives a pool of unmonitored traces can show bounds the
    precision far more than the spread between seeds: 0 of 96 is an FPR
    anywhere under ~3%, not 0%. So the seeds' false positives (each at its own
    best threshold) are pooled, FPR gets a Clopper-Pearson interval, and the
    interval's ends give precision's. Returns (point, low, high, false positives).
    """
    from scipy.stats import beta

    n = np.array(entry["best_n_unseen"], dtype=float)
    fp = int(round(float(np.sum(np.array(entry["best_fprs"]) * n))))
    total = int(n.sum())
    tpr, wpr = np.mean(entry["best_tprs"]), np.mean(entry["best_wprs"])
    fpr_lo = beta.ppf(0.025, fp, total - fp + 1) if fp else 0.0
    fpr_hi = beta.ppf(0.975, fp + 1, total - fp) if fp < total else 1.0

    def prec(fpr):
        return 100 * b * tpr / (b * (tpr + wpr) + (1 - b) * fpr)

    return prec(fp / total), prec(fpr_hi), prec(fpr_lo), fp


def precision(prec, collection):
    rates = [b for b in prec["base_rates"] if b <= 0.2]
    fig, ax = plt.subplots(figsize=(4.0, 2.9))
    first = next(iter(prec["scenarios"].values()))["base_rates"][str(rates[0])]
    if "best_n_unseen" not in first:
        print("  skip precision: rerun evaluate_budget.py --precision-from for the counts")
        plt.close(fig)
        return
    # Nudge the arms apart on the log axis so their intervals do not cover each other.
    nudge = {"baseline": 0.92, "obfs4": 1.0, "snowflake": 1.087}
    for arm in ARMS:
        e = prec["scenarios"].get(f"open_world_{arm}")
        if not e:
            continue
        pts = [precision_interval(e["base_rates"][str(b)], b) for b in rates]
        xs = [b * nudge[arm] for b in rates]
        mid = np.array([p[0] for p in pts])
        err = np.array([[p[0] - p[1] for p in pts], [p[2] - p[0] for p in pts]])
        ax.errorbar(xs, mid, yerr=err, color=ARM_COLOR[arm], linewidth=2, capsize=3,
                    elinewidth=1, fmt="none")
        ax.plot(xs, mid, color=ARM_COLOR[arm], linewidth=2)
        # Hollow: not one false positive, so the point is only the top of its range.
        for x, (p, _, _, fp) in zip(xs, pts):
            ax.plot(x, p, marker=ARM_MARKER[arm], markersize=5.5, color=ARM_COLOR[arm],
                    markerfacecolor="white" if fp == 0 else ARM_COLOR[arm], markeredgewidth=1.4)
    ax.set_xscale("log")
    ax.set_xticks(rates, [f"{100 * b:g}%".replace(".", ",") for b in rates])
    ax.minorticks_off()
    ax.invert_xaxis()
    ax.set_xlabel("bázisráta: a megfigyelt oldalakra eső látogatások aránya")
    ax.set_ylabel("legjobb precizitás, TPR ≥ 50% (%)")
    ax.set_ylim(0, 102)
    Line2D = matplotlib.lines.Line2D
    handles = [Line2D([], [], color=ARM_COLOR[a], lw=2, marker=ARM_MARKER[a], ms=5.5,
                      label=ARM_LABEL[a]) for a in ARMS if f"open_world_{a}" in prec["scenarios"]]
    handles.append(Line2D([], [], ls="", marker="o", mfc="white", mec=MUTED, mew=1.4, ms=5.5,
                          label="0 hamis pozitív: csak felső korlát"))
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=2,
              columnspacing=1.2)
    save(fig, collection, "precision")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--collection", required=True)
    p.add_argument("--suffix", default="cells_gpu", help="results file suffix after the collection")
    args = p.parse_args()
    style()
    c, s = args.collection, args.suffix
    transport = load(f"metrics_transport_{c}_{s}.json")
    budget_run = load(f"metrics_budget_{c}_{s}.json")
    # R3 from the best open-world run there is: with the extra test-only pool
    # (S2), then the 2026-10 rerun with per-trace scores (not bounded by the old
    # 0.95 grid), then the transport file.
    for prec_name in (f"metrics_openworld_{c}_{s}_extra_precision.json",
                      f"metrics_openworld_{c}_{s}_precision.json",
                      f"metrics_transport_{c}_{s}_precision.json"):
        if os.path.exists(os.path.join(FIGURES, prec_name)):
            break
    prec = load(prec_name)
    if transport:
        cross_matrix(transport, c)
    if budget_run:
        budget(budget_run["scenarios"], transport, c)
        curve(budget_run["scenarios"], c)
    if prec:
        precision(prec, c)


if __name__ == "__main__":
    main()

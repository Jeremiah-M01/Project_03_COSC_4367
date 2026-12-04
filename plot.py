"""
plot.py - turns results/sweep.csv into the report's figures.
Needs matplotlib:  pip install matplotlib
Run:  python3 plot.py            (reads results/sweep.csv, writes results/*.png)
      python3 plot.py --csv other.csv --outdir somewhere
"""
import argparse
import csv
import os

import matplotlib
matplotlib.use("Agg")  # no window, just save files
import matplotlib.pyplot as plt


def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("alphabet", "N", "M", "D", "myers_ops", "dp_ops"):
            r[k] = int(r[k])
        for k in ("D_over_N", "myers_ms", "dp_ms", "ops_over_expected"):
            r[k] = float(r[k])
    return rows


def time_vs_d(rows, outdir):
    """One panel per alphabet: Myers time / DP time against D/N, one line per N."""
    alphabets = sorted({r["alphabet"] for r in rows})
    sizes = sorted({r["N"] for r in rows})
    fig, axes = plt.subplots(1, len(alphabets), figsize=(5 * len(alphabets), 4), sharey=True)
    if len(alphabets) == 1:
        axes = [axes]
    for ax, alpha in zip(axes, alphabets):
        for n in sizes:
            g = sorted((r for r in rows if r["alphabet"] == alpha and r["N"] == n),
                       key=lambda r: r["D_over_N"])
            ax.plot([r["D_over_N"] for r in g], [r["myers_ms"] / r["dp_ms"] for r in g],
                    marker="o", ms=3, label=f"N={n}")
        ax.axhline(1, color="gray", ls="--", lw=1)  # above this line DP is faster
        ax.set_yscale("log")
        ax.set_title(f"alphabet = {alpha}")
        ax.set_xlabel("D / N")
    axes[0].set_ylabel("Myers time / DP time (log)")
    axes[0].legend()
    fig.suptitle("Myers vs DP running time (above 1 = DP wins)")
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "time_ratio.png"), dpi=150)


def ops_vs_bound(rows, outdir):
    """Myers ops against (N+M)D, the paper's worst-case bound."""
    fig, ax = plt.subplots(figsize=(5.5, 4))
    for alpha in sorted({r["alphabet"] for r in rows}):
        g = [r for r in rows if r["alphabet"] == alpha and r["D"] > 0]
        ax.scatter([(r["N"] + r["M"]) * r["D"] for r in g], [r["myers_ops"] for r in g],
                   s=10, label=f"alphabet {alpha}")
    lo = min((r["N"] + r["M"]) * r["D"] for r in rows if r["D"] > 0)
    hi = max((r["N"] + r["M"]) * r["D"] for r in rows)
    ax.plot([lo, hi], [lo, hi], color="gray", ls="--", lw=1, label="ops = (N+M)D")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("(N+M) * D")
    ax.set_ylabel("Myers ops")
    ax.set_title("Myers ops vs worst-case bound")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "ops_vs_bound.png"), dpi=150)


def expected_ratio(rows, outdir):
    """ops / (N+M+D^2). Flat lines mean the expected-case claim holds."""
    fig, ax = plt.subplots(figsize=(5.5, 4))
    for alpha in sorted({r["alphabet"] for r in rows}):
        g = sorted((r for r in rows if r["alphabet"] == alpha and r["D"] > 0),
                   key=lambda r: r["D_over_N"])
        ax.scatter([r["D_over_N"] for r in g], [r["ops_over_expected"] for r in g],
                   s=10, label=f"alphabet {alpha}")
    ax.set_xlabel("D / N")
    ax.set_ylabel("Myers ops / (N+M+D^2)")
    ax.set_title("Expected-case bound check")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "expected_ratio.png"), dpi=150)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="results/sweep.csv")
    parser.add_argument("--outdir", default="results")
    args = parser.parse_args()
    rows = load(args.csv)
    os.makedirs(args.outdir, exist_ok=True)
    time_vs_d(rows, args.outdir)
    ops_vs_bound(rows, args.outdir)
    expected_ratio(rows, args.outdir)
    print(f"saved time_ratio.png, ops_vs_bound.png, expected_ratio.png to {args.outdir}")


if __name__ == "__main__":
    main()

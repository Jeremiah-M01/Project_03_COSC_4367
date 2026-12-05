# plot_space.py - figures for the linear space experiment, from results/space.csv.
# Needs matplotlib:  pip install matplotlib
# Run:  python3 plot_space.py        (writes results/space_memory.png and results/space_time.png)

import argparse
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NAMES = [("dp", "DP table"), ("myers", "Myers (keeps every round)"), ("linear", "Myers linear space")]


def load(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in r:
            r[k] = float(r[k])
    return rows


def memory(rows, outdir):
    """Peak memory against N for a few D/N values."""
    sizes = sorted({r["N"] for r in rows})
    fractions = sorted({r["edit_fraction"] for r in rows})
    fig, axes = plt.subplots(1, len(fractions), figsize=(3.4 * len(fractions), 3.8), sharey=True)
    for ax, fraction in zip(axes, fractions):
        group = sorted((r for r in rows if r["edit_fraction"] == fraction), key=lambda r: r["N"])
        for key, label in NAMES:
            ax.plot([r["N"] for r in group], [r[key + "_kb"] for r in group], marker="o", ms=4, label=label)
        ax.set_yscale("log")
        ax.set_title(f"edits = {fraction:g} N")
        ax.set_xlabel("N")
        ax.set_xticks(sizes)
    axes[0].set_ylabel("peak memory (KB, log)")
    axes[0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "space_memory.png"), dpi=150)


def time_cost(rows, outdir):
    """Linear space time divided by basic Myers time, against D/N."""
    fig, ax = plt.subplots(figsize=(5.5, 4))
    for n in sorted({r["N"] for r in rows}):
        group = sorted((r for r in rows if r["N"] == n), key=lambda r: r["D_over_N"])
        ax.plot([r["D_over_N"] for r in group], [r["linear_ms"] / r["myers_ms"] for r in group],
                marker="o", ms=4, label=f"N={int(n)}")
    ax.axhline(1, color="gray", ls="--", lw=1)
    ax.set_xlabel("D / N")
    ax.set_ylabel("linear space time / basic Myers time")
    ax.set_title("What the linear space version costs in time")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "space_time.png"), dpi=150)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="results/space.csv")
    parser.add_argument("--outdir", default="results")
    args = parser.parse_args()
    rows = load(args.csv)
    os.makedirs(args.outdir, exist_ok=True)
    memory(rows, args.outdir)
    time_cost(rows, args.outdir)
    print(f"saved space_memory.png and space_time.png to {args.outdir}")


if __name__ == "__main__":
    main()

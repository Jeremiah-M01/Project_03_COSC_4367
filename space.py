#space.py - what does the linear space refinement buy, and what does it cost?

# Three algorithms that all return an edit script are compared on the same pairs:
#     dp_script       full N x M table                  O(NM) space
#     myers_script    keeps every round for the walk    O(D^2) space
#     linear_script   middle snake, divide and conquer  O(N+M) space
# for each one we record the run time and the peak memory (tracemalloc).
# time and memory are measured in separate runs because tracemalloc slows the code down.

# Run (reproduces the report):
#     python3 space.py
# Quick check (a few seconds):
#     python3 space.py --quick
# Flags:
#     --sizes 500 1000 2000        lengths N to test
#     --fractions 0.01 0.05 0.2 0.5 1.0   edits as a fraction of N
#     --alphabet 26                alphabet size
#     --repeats 3                  timing runs per point (median is kept)
#     --seed 42                    random seed
#     --out results/space.csv      where the CSV goes

import argparse
import csv
import os
import random
import statistics
import time
import tracemalloc

import algorithms
import linear_space
from generate import create_pair

ALGORITHMS = [
    ("dp", algorithms.dp_script),
    ("myers", algorithms.myers_script),
    ("linear", linear_space.linear_script),
]


def median_ms(function, seq_a, seq_b, repeats):
    times = []
    for _ in range(repeats):
        start = time.perf_counter()
        result = function(seq_a, seq_b)
        times.append((time.perf_counter() - start) * 1000)
    return result, statistics.median(times)


def peak_kb(function, seq_a, seq_b):
    tracemalloc.start()
    function(seq_a, seq_b)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return peak / 1024


def main():
    parser = argparse.ArgumentParser(description="time and memory of the three script algorithms")
    parser.add_argument("--sizes", type=int, nargs="+", default=[500, 1000, 2000])
    parser.add_argument("--fractions", type=float, nargs="+", default=[0.01, 0.05, 0.2, 0.5, 1.0])
    parser.add_argument("--alphabet", type=int, default=26)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="results/space.csv")
    parser.add_argument("--quick", action="store_true", help="small sizes, 1 repeat")
    args = parser.parse_args()
    if args.quick:
        args.sizes, args.repeats = [200, 400], 1

    rng = random.Random(args.seed)
    rows = []
    print(f"{'N':>6}{'D':>7}{'D/N':>7}  {'DP ms':>9}{'Myers ms':>10}{'Linear ms':>11}"
          f"  {'DP KB':>9}{'Myers KB':>10}{'Linear KB':>11}")
    for n in args.sizes:
        for fraction in args.fractions:
            seq_a, seq_b = create_pair(n, fraction, args.alphabet, rng)
            row = {"N": n, "M": len(seq_b), "edit_fraction": fraction}
            for name, function in ALGORITHMS:
                (d, script), ms = median_ms(function, seq_a, seq_b, args.repeats)
                assert algorithms.apply_script(script) == (list(seq_a), list(seq_b)), name + " script is wrong"
                row["D"] = d
                row[name + "_ms"] = round(ms, 3)
                row[name + "_kb"] = round(peak_kb(function, seq_a, seq_b), 1)
            row["D_over_N"] = round(row["D"] / n, 4)
            rows.append(row)
            print(f"{n:>6}{row['D']:>7}{row['D_over_N']:>7.2f}  {row['dp_ms']:>9.1f}{row['myers_ms']:>10.1f}"
                  f"{row['linear_ms']:>11.1f}  {row['dp_kb']:>9.0f}{row['myers_kb']:>10.0f}{row['linear_kb']:>11.0f}")

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()

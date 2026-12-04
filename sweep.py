"""
sweep.py - Where does DP overtake Myers?

For each alphabet size and length N we make pairs with more and more edits
(paper's random model, generate.create_pair), plus one unrelated pair, and time
myers_length against dp_length. Both only return D and both use O(N) space,
so it is a fair race.

Run (reproduces the report):
    python3 sweep.py
Quick check (about 10 seconds):
    python3 sweep.py --quick
Flags:
    --sizes 500 1000 2000 4000   lengths N to test
    --alphabets 4 26 256         alphabet sizes
    --repeats 3                  timing runs per point (median is kept)
    --seed 42                    random seed
    --out results/sweep.csv      where the CSV goes
"""
import argparse
import csv
import os
import random
import statistics
import time

import algorithms
from generate import create_pair, unrelated_pair

# edits as a fraction of N (2.0 means B is basically all new symbols)
EDIT_FRACTIONS = [0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0, 1.5, 2.0]


def time_it(function, seq_a, seq_b, key, repeats):
    """Median time in ms, the result, and the op count from one run."""
    times = []
    for _ in range(repeats):
        algorithms.reset_ops()
        start = time.perf_counter()
        result = function(seq_a, seq_b)
        times.append((time.perf_counter() - start) * 1000)
    return result, algorithms.ops[key], statistics.median(times)


def measure(seq_a, seq_b, repeats):
    d, myers_ops, myers_ms = time_it(algorithms.myers_length, seq_a, seq_b, "myers_steps", repeats)
    d_dp, dp_ops, dp_ms = time_it(algorithms.dp_length, seq_a, seq_b, "dp_cells", repeats)
    assert d == d_dp, "Myers and DP disagree"
    n, m = len(seq_a), len(seq_b)
    return {
        "N": n, "M": m, "D": d,
        "D_over_N": d / n,
        "myers_ops": myers_ops, "dp_ops": dp_ops,
        "myers_ms": round(myers_ms, 3), "dp_ms": round(dp_ms, 3),
        # paper: worst case O((N+M)D), expected O(N+M+D^2)
        "ops_over_worst": myers_ops / ((n + m) * d) if d else "",
        "ops_over_expected": myers_ops / (n + m + d * d),
    }


def crossover(rows, a_key, b_key):
    """D/N where column a first passes column b (interpolated). None if it never does."""
    rows = sorted(rows, key=lambda r: r["D_over_N"])
    prev = None
    for r in rows:
        gap = r[a_key] - r[b_key]
        if gap > 0:
            if prev is None:
                return r["D_over_N"]
            prev_gap = prev[a_key] - prev[b_key]
            t = -prev_gap / (gap - prev_gap)
            return prev["D_over_N"] + t * (r["D_over_N"] - prev["D_over_N"])
        prev = r
    return None


def main():
    parser = argparse.ArgumentParser(description="Myers vs DP crossover sweep")
    parser.add_argument("--sizes", type=int, nargs="+", default=[500, 1000, 2000, 4000])
    parser.add_argument("--alphabets", type=int, nargs="+", default=[4, 26, 256])
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="results/sweep.csv")
    parser.add_argument("--quick", action="store_true", help="small sizes, 1 repeat")
    args = parser.parse_args()
    if args.quick:
        args.sizes, args.repeats = [200, 400], 1

    rng = random.Random(args.seed)
    rows = []
    print(f"{'alpha':>6}{'N':>6}{'edits':>9}{'D':>7}{'D/N':>7}"
          f"{'Myers ops':>13}{'DP ops':>13}{'Myers ms':>11}{'DP ms':>10}")
    for alphabet in args.alphabets:
        for n in args.sizes:
            cases = [(f, create_pair(n, f, alphabet, rng)) for f in EDIT_FRACTIONS]
            cases.append(("unrelated", unrelated_pair(n, alphabet, rng)))
            for label, (seq_a, seq_b) in cases:
                row = {"alphabet": alphabet, "edit_fraction": label}
                row.update(measure(seq_a, seq_b, args.repeats))
                rows.append(row)
                print(f"{alphabet:>6}{n:>6}{str(label):>9}{row['D']:>7}{row['D_over_N']:>7.2f}"
                      f"{row['myers_ops']:>13,}{row['dp_ops']:>13,}"
                      f"{row['myers_ms']:>11.1f}{row['dp_ms']:>10.1f}")

    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nwrote {len(rows)} rows to {args.out}")

    # summary: where Myers stops winning
    print("\nCROSSOVER (D/N where Myers becomes slower than DP)")
    print(f"{'alpha':>6}{'N':>6}{'by time':>10}{'by ops':>10}{'max D/N':>10}")
    for alphabet in args.alphabets:
        for n in args.sizes:
            group = [r for r in rows if r["alphabet"] == alphabet and r["N"] == n]
            t = crossover(group, "myers_ms", "dp_ms")
            o = crossover(group, "myers_ops", "dp_ops")
            top = max(r["D_over_N"] for r in group)
            show = lambda x: "never" if x is None else f"{x:.2f}"
            print(f"{alphabet:>6}{n:>6}{show(t):>10}{show(o):>10}{top:>10.2f}")


if __name__ == "__main__":
    main()

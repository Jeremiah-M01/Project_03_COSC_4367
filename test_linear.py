# test_linear.py - correctness checks for linear_space.py
# Run: python3 test_linear.py
# The linear space script has to use exactly D edits (same D as DP and the basic Myers) and rebuild both A and B.

import random

from algorithms import dp_length, myers_length, myers_script, apply_script, count_edits
from linear_space import linear_script
from generate import create_pair, unrelated_pair
from test import brute_force_d


def check(a, b, expected=None):
    d_lin, script = linear_script(a, b)
    d_ref = dp_length(a, b) if expected is None else expected
    if not (d_lin == d_ref == myers_length(a, b)):
        return False
    if count_edits(script) != d_lin:
        return False
    return apply_script(script) == (list(a), list(b))


def main():
    rng = random.Random(11)
    total = 0
    failed = 0

    # paper's example (Fig. 1): D = 5
    total += 1
    failed += not check("abcabba", "cbabac", expected=5)

    for a, b in [("", ""), ("", "abc"), ("abc", ""), ("abc", "abc"), ("a", "b"),
                 ("ab", "ba"), ("aaaa", "aa"), ("abab", "baba")]:
        total += 1
        failed += not check(a, b, expected=brute_force_d(a, b))

    # small random pairs against brute force, both odd and even lengths
    for _ in range(500):
        a = [rng.randrange(3) for _ in range(rng.randrange(0, 10))]
        b = [rng.randrange(3) for _ in range(rng.randrange(0, 10))]
        total += 1
        failed += not check(a, b, expected=brute_force_d(a, b))

    # medium pairs, DP is the reference
    for alphabet in (2, 4, 26, 256):
        for frac in (0, 0.05, 0.3, 1.0):
            for size in (50, 201, 400):
                a, b = create_pair(size, frac, alphabet, rng)
                total += 1
                failed += not check(a, b)
        a, b = unrelated_pair(300, alphabet, rng)
        total += 1
        failed += not check(a, b)

    # the linear space script should be one of the optimal scripts, same length as the basic one
    a, b = create_pair(500, 0.2, 4, rng)
    total += 1
    failed += not (count_edits(linear_script(a, b)[1]) == count_edits(myers_script(a, b)[1]))

    print(f"passed {total - failed}/{total}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

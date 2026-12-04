"""
test.py - correctness checks for algorithms.py
Run: python3 test.py
Brute force, DP and Myers must agree on D, and both edit scripts must rebuild A and B.
"""
import itertools
import random

from algorithms import dp_length, dp_script, myers_length, myers_script, apply_script, count_edits
from generate import create_pair, unrelated_pair


def brute_force_d(a, b):
    """Try every subsequence of a, longest first, until one is also in b."""
    def in_b(sub):
        it = iter(b)
        return all(s in it for s in sub)
    for size in range(len(a), -1, -1):
        for picks in itertools.combinations(a, size):
            if in_b(picks):
                return len(a) + len(b) - 2 * size


def check_pair(a, b, expected=None):
    """Returns True if every algorithm agrees and both scripts are valid."""
    d_dp = dp_length(a, b)
    d_my = myers_length(a, b)
    d_dps, s_dp = dp_script(a, b)
    d_mys, s_my = myers_script(a, b)
    if expected is None:
        expected = d_dp
    if not (d_dp == d_my == d_dps == d_mys == expected):
        return False
    # scripts have to rebuild both sequences and use exactly D edits
    for s, d in ((s_dp, d_dps), (s_my, d_mys)):
        if apply_script(s) != (list(a), list(b)) or count_edits(s) != d:
            return False
    return True


def main():
    rng = random.Random(7)
    failed = 0
    total = 0

    # paper's example (Fig. 1): D = 5
    total += 1
    failed += not check_pair("abcabba", "cbabac", expected=5)

    # edge cases
    for a, b in [("", ""), ("", "abc"), ("abc", ""), ("abc", "abc"), ("a", "b")]:
        total += 1
        failed += not check_pair(a, b, expected=brute_force_d(a, b))

    # small random pairs checked against brute force
    for _ in range(300):
        a = [rng.randrange(3) for _ in range(rng.randrange(0, 9))]
        b = [rng.randrange(3) for _ in range(rng.randrange(0, 9))]
        total += 1
        failed += not check_pair(a, b, expected=brute_force_d(a, b))

    # bigger pairs from generate.py, DP is the reference here
    for alphabet in (2, 4, 26, 256):
        for frac in (0, 0.1, 0.5, 1.0):
            a, b = create_pair(200, frac, alphabet, rng)
            total += 1
            failed += not check_pair(a, b)
        a, b = unrelated_pair(200, alphabet, rng)
        total += 1
        failed += not check_pair(a, b)

    print(f"passed {total - failed}/{total}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

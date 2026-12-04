import random
import time
import statistics

import algorithms

# Skeleton test runner
# Can be modified to print out different outputs for our proposed tests
# Currently prints some generated tests for different sizes of n from a practice genetic sequence alphabet of 4 characters
# Output contains the runtime, and total operations for the Myers implementation and Dynamic programing implementation

# --------------------------------------------------
# Configuration
# --------------------------------------------------

SEED = 42
REPEATS = 5

ALPHABET = "ACGT"

rng = random.Random(SEED)


# --------------------------------------------------
# Dataset Generation
# --------------------------------------------------

def generate_sequence(length):
    """Generate a random sequence."""
    return "".join(rng.choices(ALPHABET, k=length))


def generate_similar_pair(length, change_percentage):
    """
    Generate two sequences of equal length with a specified
    percentage of changed positions.

    Note: A substitution requires one deletion and one insertion.
    """
    seq_a = generate_sequence(length)
    seq_b = list(seq_a)

    num_changes = int(length * change_percentage)

    positions = rng.sample(
        range(length),
        num_changes
    )

    for pos in positions:
        choices = [c for c in ALPHABET if c != seq_b[pos]]
        seq_b[pos] = rng.choice(choices)

    return seq_a, "".join(seq_b)


# Helpers for generating specific types of test cases
# Characters used exclusively for insertions.
INSERT_ALPHABET = "XYZ"


def generate_identical_pair(length):
    """Generate two identical sequences."""
    seq_a = generate_sequence(length)
    return seq_a, seq_a


def generate_insertions_only(length, num_insertions):
    """
    Generate B by inserting characters into A.

    The inserted characters are not in ALPHABET,
    so the expected edit distance is num_insertions.
    """
    seq_a = generate_sequence(length)
    seq_b = list(seq_a)

    for _ in range(num_insertions):
        position = rng.randrange(len(seq_b) + 1)
        character = rng.choice(INSERT_ALPHABET)

        seq_b.insert(position, character)

    return seq_a, "".join(seq_b)


def generate_deletions_only(length, num_deletions):
    """
    Generate B by deleting characters from A.
    """
    seq_a = generate_sequence(length)

    deleted_positions = set(
        rng.sample(range(length), num_deletions)
    )

    seq_b = "".join(
        character
        for index, character in enumerate(seq_a)
        if index not in deleted_positions
    )

    return seq_a, seq_b


def generate_mixed_pair(length, num_insertions, num_deletions):
    """
    Generate B by performing both insertions and deletions.

    First delete characters from A, then insert new
    characters into the resulting sequence.
    """
    seq_a = generate_sequence(length)

    # Perform deletions
    deleted_positions = set(
        rng.sample(range(length), num_deletions)
    )

    seq_b = [
        character
        for index, character in enumerate(seq_a)
        if index not in deleted_positions
    ]

    # Perform insertions
    for _ in range(num_insertions):
        position = rng.randrange(len(seq_b) + 1)
        character = rng.choice(INSERT_ALPHABET)

        seq_b.insert(position, character)

    return seq_a, "".join(seq_b)


# Research paper example
PAPER_A = "abcabba"
PAPER_B = "cbabac"


def generate_test_cases():

    test_cases = []

    # Note if edit counts are too large relative to the length for delete count, the program will treat the number of edit counts 
    # equal to the length of the sequence as the maximum number of edits possible. 
    # This is because you cannot delete more characters than are present in the sequence.
    lengths = [50, 100, 200, 400]
    edit_counts = [0, 5, 10, 20]

    # lengths = [500, 1000, 1500] # larger lengths for more significant benchmarking
    # edit_counts = [0, 100, 150, 200, 400] # larger edit counts for more significant benchmarking

    # --------------------------------------------------
    # 1. Identical sequences
    # --------------------------------------------------

    for length in lengths:

        seq_a, seq_b = generate_identical_pair(length)

        test_cases.append({
            "name": f"Identical N={length}",
            "seq_a": seq_a,
            "seq_b": seq_b,
            "expected_distance": 0,
            "category": "identical"
        })

    # --------------------------------------------------
    # 2. Insertions only
    # --------------------------------------------------

    for length in lengths:
        for count in edit_counts:

            seq_a, seq_b = generate_insertions_only(
                length, count
            )

            test_cases.append({
                "name": f"Insert N={length} K={count}",
                "seq_a": seq_a,
                "seq_b": seq_b,
                "expected_distance": count,
                "category": "insertions"
            })

    # --------------------------------------------------
    # 3. Deletions only
    # --------------------------------------------------

    for length in lengths:
        for count in edit_counts:
            # can't delete more symbols than A has
            if count > length:
                continue

            seq_a, seq_b = generate_deletions_only(
                length, count
            )

            test_cases.append({
                "name": f"Delete N={length} K={count}",
                "seq_a": seq_a,
                "seq_b": seq_b,
                "expected_distance": count,
                "category": "deletions"
            })

    # --------------------------------------------------
    # 4. Mixed insertions and deletions
    # --------------------------------------------------

    for length in lengths:
        for count in edit_counts:
            # same limit as deletions
            if count > length:
                continue

            seq_a, seq_b = generate_mixed_pair(
                length,
                num_insertions=count,
                num_deletions=count
            )

            test_cases.append({
                "name": f"Mixed N={length} K={count}+{count}",
                "seq_a": seq_a,
                "seq_b": seq_b,
                "expected_distance": count * 2,
                "category": "mixed"
            })

    # --------------------------------------------------
    # 5. Research paper example
    # --------------------------------------------------

    test_cases.append({
        "name": "Research Paper Example",
        "seq_a": PAPER_A,
        "seq_b": PAPER_B,
        "expected_distance": 5,
        "category": "paper"
    })

    return test_cases



# --------------------------------------------------
# Benchmark Helper
# --------------------------------------------------

def benchmark(function, seq_a, seq_b, operation_key):
    """
    Execute an algorithm multiple times.

    Returns:
        result: Result from the final execution
        operations: Operation counter
        median_time: Median execution time in seconds
    """

    times = []
    result = None
    operations = 0

    for _ in range(REPEATS):

        algorithms.reset_ops()

        start = time.perf_counter()

        result = function(seq_a, seq_b)

        elapsed = time.perf_counter() - start

        times.append(elapsed)

        # Capture operations before the next reset.
        operations = algorithms.ops[operation_key]

    return result, operations, statistics.median(times)


# --------------------------------------------------
# Experiment A: Distance Calculation
# --------------------------------------------------

def run_distance_tests(test_cases):

    print("\nEXPERIMENT A: DISTANCE CALCULATION")
    print("=" * 100)

    print(
        f"{'Test Case':<25}"
        f"{'Distance':>10}"
        f"{'DP Ops':>15}"
        f"{'Myers Ops':>15}"
        f"{'DP ms':>15}"
        f"{'Myers ms':>15}"
        f"{'Correct':>10}"
    )

    print("-" * 100)

    results = []

    for case in test_cases:

        seq_a = case["seq_a"]
        seq_b = case["seq_b"]

        # DP distance
        dp_result, dp_ops, dp_time = benchmark(
            algorithms.dp_length,
            seq_a,
            seq_b,
            "dp_cells"
        )

        # Myers distance
        myers_result, myers_ops, myers_time = benchmark(
            algorithms.myers_length,
            seq_a,
            seq_b,
            "myers_steps"
        )

        expected = case["expected_distance"]

        correct = (
            dp_result == myers_result
            and dp_result == expected
        )

        results.append({
            "name": case["name"],
            "dp_distance": dp_result,
            "myers_distance": myers_result,
            "dp_ops": dp_ops,
            "myers_ops": myers_ops,
            "dp_time": dp_time,
            "myers_time": myers_time,
            "correct": correct
        })

        print(
            f"{case['name']:<25}"
            f"{str(dp_result):>10}"
            f"{dp_ops:>15,}"
            f"{myers_ops:>15,}"
            f"{dp_time * 1000:>15.4f}"
            f"{myers_time * 1000:>15.4f}"
            f"{str(correct):>10}"
        )

    print("=" * 100)

    passed = sum(r["correct"] for r in results)

    print(f"Distance tests passed: {passed}/{len(results)}")

    return results


# --------------------------------------------------
# Experiment B: Script Reconstruction
# --------------------------------------------------

def run_script_tests(test_cases):

    print("\nEXPERIMENT B: EDIT SCRIPT RECONSTRUCTION")
    print("=" * 115)

    print(
        f"{'Test Case':<25}"
        f"{'Distance':>10}"
        f"{'DP Ops':>15}"
        f"{'Myers Ops':>15}"
        f"{'DP ms':>15}"
        f"{'Myers ms':>15}"
        f"{'DP Valid':>12}"
        f"{'Myers Valid':>14}"
    )

    print("-" * 115)

    results = []

    for case in test_cases:

        seq_a = case["seq_a"]
        seq_b = case["seq_b"]

        # DP script reconstruction
        dp_result, dp_ops, dp_time = benchmark(
            algorithms.dp_script,
            seq_a,
            seq_b,
            "dp_cells"
        )

        dp_distance, dp_script = dp_result

        # Myers script reconstruction
        myers_result, myers_ops, myers_time = benchmark(
            algorithms.myers_script,
            seq_a,
            seq_b,
            "myers_steps"
        )

        myers_distance, myers_script = myers_result
        expected = case["expected_distance"]

        # Validate DP script
        dp_rebuilt_a, dp_rebuilt_b = algorithms.apply_script(
            dp_script
        )

        dp_valid = (
            dp_rebuilt_a == list(seq_a)
            and dp_rebuilt_b == list(seq_b)
            and algorithms.count_edits(dp_script) == dp_distance
            and dp_distance == expected
        )

        # Validate Myers script
        myers_rebuilt_a, myers_rebuilt_b = algorithms.apply_script(
            myers_script
        )

        myers_valid = (
            myers_rebuilt_a == list(seq_a)
            and myers_rebuilt_b == list(seq_b)
            and algorithms.count_edits(myers_script) == myers_distance
            and myers_distance == expected
        )

        results.append({
            "name": case["name"],
            "dp_distance": dp_distance,
            "myers_distance": myers_distance,
            "dp_ops": dp_ops,
            "myers_ops": myers_ops,
            "dp_time": dp_time,
            "myers_time": myers_time,
            "dp_valid": dp_valid,
            "myers_valid": myers_valid
        })

        print(
            f"{case['name']:<25}"
            f"{str(dp_distance):>10}"
            f"{dp_ops:>15,}"
            f"{myers_ops:>15,}"
            f"{dp_time * 1000:>15.4f}"
            f"{myers_time * 1000:>15.4f}"
            f"{str(dp_valid):>12}"
            f"{str(myers_valid):>14}"
        )

    print("=" * 115)

    dp_passed = sum(r["dp_valid"] for r in results)
    myers_passed = sum(r["myers_valid"] for r in results)

    print(f"DP script tests passed: {dp_passed}/{len(results)}")
    print(f"Myers script tests passed: {myers_passed}/{len(results)}")

    return results


# --------------------------------------------------
# Main
# --------------------------------------------------

def main():

    test_cases = generate_test_cases()

    print("\nINSERTION-DELETION EDIT DISTANCE TEST RUNNER")
    print(f"Random seed: {SEED}")
    print(f"Number of test cases: {len(test_cases)}")
    print(f"Repetitions per algorithm: {REPEATS}")

    distance_results = run_distance_tests(test_cases)

    script_results = run_script_tests(test_cases)

    print("\nFINAL SUMMARY")
    print("=" * 60)

    print(
        "Distance calculations agree:",
        sum(r["correct"] for r in distance_results),
        "/",
        len(distance_results)
    )

    print(
        "DP scripts valid:",
        sum(r["dp_valid"] for r in script_results),
        "/",
        len(script_results)
    )

    print(
        "Myers scripts valid:",
        sum(r["myers_valid"] for r in script_results),
        "/",
        len(script_results)
    )


if __name__ == "__main__":
    main()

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


def generate_test_cases():

    test_cases = []

    lengths = [50, 100, 200, 400]
    change_percentages = [0.0, 0.10, 0.25, 0.50]

    for length in lengths:
        for percentage in change_percentages:

            seq_a, seq_b = generate_similar_pair(
                length,
                percentage
            )

            test_cases.append({
                "name": f"N={length}, changes={percentage:.0%}",
                "seq_a": seq_a,
                "seq_b": seq_b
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

        correct = dp_result == myers_result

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

        # Validate DP script
        dp_rebuilt_a, dp_rebuilt_b = algorithms.apply_script(
            dp_script
        )

        dp_valid = (
            dp_rebuilt_a == list(seq_a)
            and dp_rebuilt_b == list(seq_b)
            and algorithms.count_edits(dp_script) == dp_distance
        )

        # Validate Myers script
        myers_rebuilt_a, myers_rebuilt_b = algorithms.apply_script(
            myers_script
        )

        myers_valid = (
            myers_rebuilt_a == list(seq_a)
            and myers_rebuilt_b == list(seq_b)
            and algorithms.count_edits(myers_script) == myers_distance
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

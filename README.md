# Project_03_COSC_4367
We are going to implement and test the paper's claims against the straightforward DP solution. Myers solves the shortest edit script problem in a greedily in a O((N+M)D) time, claims O(N+M+D²)
expected time, and offers a linear space variant, but acknowledges that it loses when D is large. We will implement his basic and linear space algorithms alongside the classic O(NM)  dynamic programming solution then compare their run-times on both generated and real world file inputs. The end goal is to identify the conditions under which Myers algorithm is faster, and the point at which differences grow large enough for DP to overtake it.


## How to run
Python 3, no extra packages except matplotlib for the plots.

| Command | What it does |
|---|---|
| `python3 test.py` | Correctness checks: brute force, DP and Myers agree on D, and the edit scripts rebuild A and B |
| `python3 testRunner.py` | Identical / insert / delete / mixed cases and the paper's example, with timings and op counts |
| `python3 sweep.py` | Crossover experiment (N = 500-4000, alphabets 4/26/256). Writes `results/sweep.csv` and prints where DP overtakes Myers. Takes a few minutes |
| `python3 sweep.py --quick` | Small version of the sweep, about 10 seconds |
| `python3 plot.py` | Reads `results/sweep.csv` and saves the figures to `results/` (needs `pip install matplotlib`) |
| `python3 test_linear.py` | Correctness checks for the linear space version: same D as DP and Myers, and the script rebuilds A and B |
| `python3 space.py` | Time and peak memory of the DP, Myers and linear space scripts (N = 500-2000). Writes `results/space.csv`. Takes a couple of minutes |
| `python3 space.py --quick` | Small version of the space experiment, a few seconds |
| `python3 plot_space.py` | Reads `results/space.csv` and saves `space_memory.png` and `space_time.png` to `results/` (needs matplotlib) |

`sweep.py` flags: `--sizes`, `--alphabets`, `--repeats`, `--seed` (default 42), `--out`. The numbers in the report come from the default run.
`space.py` flags: `--sizes`, `--fractions`, `--alphabet`, `--repeats`, `--seed` (default 42), `--out`, `--quick`.

## Files
- `algorithms.py`: DP (`dp_length`, `dp_script`) and Myers (`myers_length`, `myers_script`), with op counters
- `linear_space.py`: the paper's linear space refinement (middle snake, divide and conquer), `linear_script`
- `space.py`, `plot_space.py`: time and memory comparison of the three script algorithms
- `test_linear.py`: correctness checks for the linear space version
- `generate.py`: random pairs using the paper's model (Section 4.1)
- `test.py`, `testRunner.py`: correctness and benchmark cases
- `sweep.py`, `plot.py`: crossover experiment and figures
- `results/`: CSV and figures from our run

## Exact block-move extension

This extension converts matching delete and insert blocks produced by Myers into
block-move operations. It reports a move cost while preserving the original Myers
distance.

### Usage

- Run correctness tests with `python3 test_extension.py`.
- Run the benchmark with `python3 extension_experiments.py`.
- Compare two UTF-8 source files with `python3 extension.py old.py new.py`.
- Add `--characters` to compare characters instead of lines.

In Python, call `extended_myers(a, b)` with either sequence or iterable type
supported by the Myers implementation. It returns:

- the original Myers edit distance;
- a list of `Block` and `Move` objects.

The `rebuild(operations)` helper reconstructs both inputs from these objects.
Coordinates are zero-based in Python and converted to one-based coordinates in
CLI output.

### Cost and matching rules

`extended_cost(operations)` counts a move as one operation. It counts each
unmatched inserted or deleted element separately, while unchanged blocks cost
nothing.

The extension:

- matches only identical, complete runs containing at least two elements;
- pairs duplicate runs greedily in Myers script order;
- does not detect partial or modified moves;
- does not guarantee a globally optimal move-aware distance;
- may miss moves if Myers chooses a different alignment.

These rules show how a move could be represented, not the author's editing
intent.

### Benchmark

The benchmark uses unique synthetic lines and known relocations. For these cases,
precision and recall are defined as:

- **Precision:** detected moves that match the known relocation;
- **Recall:** known relocations that the extension detected.

Blank precision or recall values indicate that the metric is undefined for that
row. Timing results are medians of five runs. Peak Python allocation is measured
separately with `tracemalloc`. The benchmark does not objectively measure
readability.

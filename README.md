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

`sweep.py` flags: `--sizes`, `--alphabets`, `--repeats`, `--seed` (default 42), `--out`. The numbers in the report come from the default run.

## Files
- `algorithms.py`: DP (`dp_length`, `dp_script`) and Myers (`myers_length`, `myers_script`), with op counters
- `generate.py`: random pairs using the paper's model (Section 4.1)
- `test.py`, `testRunner.py`: correctness and benchmark cases
- `sweep.py`, `plot.py`: crossover experiment and figures
- `results/`: CSV and figures from our run

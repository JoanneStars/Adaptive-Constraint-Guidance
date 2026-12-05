# Phase 4 — frozen solver validation

Freeze Phase 3 at Git commit `0bdff20` on `acg-3.0`. This patch adds a benchmark only; no solver code is changed.

## Protocol
88 new formulas: 60 random 3-SAT (16–48 variables, densities 3, 4.26, 5, four seeds each), 20 planted SAT (four per size), eight pigeonhole formulas (2–5 holes, equal pigeons or one extra). Seeds differ from both development datasets. The planted generator flips the first literal of an otherwise false clause, so it is not uniform over planted formulas. One untimed warmup per solver per formula; five timed repetitions by default, shuffled solver order using seed 4404. Fresh solver state each repetition. Save full formulas, per-formula SHA256, raw timings, environment and summaries. Timing includes solver setup, solving, and existing model checks; native timing includes model extraction and destruction. Reference computation is outside timing.

Python solvers use 3000 nodes by default. Native MiniSat22 and Glucose4 have no node cap; there is no common wall-clock timeout. This is a small-instance exploratory comparison, not a fair equal-resource competition. Nodes and conflicts have solver-dependent definitions. Native compiled code versus Python is implementation-level comparison only. Avoid comparing completed-only runtime without completion counts; median_all_ms includes budget exits, not time-to-solution for those cases. Paired speedups use per-instance median wall time on mutually correct completions only, and may be selection-biased. ACG SAT checks are internal assertions (do not run with -O); independent native SAT models are checked directly. UNSAT agreement is not proof certification. No memory analysis or formal novelty claim.

## Run
From repository root, use a new output path for every run:
```
python -m pip install python-sat
python -m unittest discover -s tests -v
python src/benchmark_acg3_phase4.py --smoke --repeats 2 --output results/acg3/phase4_windows_smoke
python src/benchmark_acg3_phase4.py --repeats 5 --output results/acg3/phase4_windows_full
```
Native API reference: https://pysathq.github.io/docs/api/solvers.html . `--python-only` explicitly omits both native solvers. Never silently substitute a different implementation.

## Preliminary container run
PySAT installation unavailable; ran Python-only smoke (50 measured runs) and full (2200 measured runs). All ten existing tests passed. Full run: BT 29/88, DPLL 88/88, ACG baseline/Phase 2/Phase 3 61/88 each, zero recorded wrong trials. Phase 3 matched status, nodes and conflicts of baseline on every timed run. Median paired wall-time speedup vs baseline 3.33x on 61 instances; guidance fraction 34.52% (Phase 2 27.99%). Both miss 25% target. DPLL finished 27 more instances than ACG. Native comparison pending. Raw outputs included. Repeated runs are not additional distinct instances; future validation should add independently sourced benchmarks and common wall time limits, and use independently checked UNSAT certificates where possible.

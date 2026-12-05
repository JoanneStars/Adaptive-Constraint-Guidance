# Adaptive Constraint Guidance (ACG)

An exploratory, classical SAT-search heuristic using locally enumerated constraint scores and adaptive conflict feedback. This repository preserves two AI-assisted Python prototypes and their archived benchmark data. It is not a proof of P=NP or a claim of a novel physical mechanism.

## Quick start
Requires Python 3.10+; no external dependencies.

```sh
python -m unittest discover -s tests -v
python src/rsd_sat_experiment.py
python src/rsd_adaptive_experiment.py
python analysis.py
```

The benchmark scripts write fresh CSVs into `src/`; archived data in `results/archived/` is not overwritten. Runtime varies with hardware. The second script can take considerable time. `analysis.py` summarizes archived data by default.

## Archived pilot
224 random 3-SAT instances (16–40 variables, four nominal clause densities, eight seeds per configuration), five variants, 3,000-node cap per run. Full adaptive guidance completed 154/224 cases; ordinary backtracking completed 79/224; a simple DPLL-style baseline completed 224/224. On 79 completed paired comparisons the reported median node ratio was 0.2022 (79.8% reduction). Median guidance overhead across all adaptive runs was 67.7%, failing the 25% target. All completed runs agreed with the prototype reference solver. These are archived observations, not independent replication. The paired result is subject to censoring and selection bias. DPLL uses a different propagation strategy, so this comparison does not isolate branching quality.

## Scope
- `src/`: original prototype scripts, preserved without algorithm changes.
- `results/archived/`: raw CSVs and original summary.
- `tests/`: small deterministic correctness tests on generated nonempty clauses with distinct variables, not certification of general CNF support.
- `research/`: protocol, mathematical explanation, related work, limitations and roadmap.
- `analysis.py`: recomputes descriptive statistics from archived CSVs.

ACG 3.0 is **planned, not implemented**. No industrial solver comparison or worst-case complexity improvement has been demonstrated. Preserve negative results and timeouts as well as successes.

Development and documentation were AI-assisted. Review the code and reproduce the benchmarks before public release. No license has been selected; choose one before distributing or accepting contributions.

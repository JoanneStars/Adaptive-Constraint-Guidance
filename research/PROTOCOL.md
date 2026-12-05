# Frozen pilot and proposed next experiment

## Archived baseline
Experiment 1: 36 cases, 8/12/16 variables, random/planted/contradictory cases, four seeds per kind. Brute force, backtracking and static guidance. Experiment 2: 224 cases, sizes 16,20,24,28,32,36,40; nominal densities 3,4,4.26,5; eight seeds per cell. Seed = 100000*n + 1000*int(density*100) + k. Clause count = round(n*density). Each clause samples three distinct variables with independently random signs. Preserve source and CSVs. Budget is 3000 visited nodes, not wall time. Budget-exceeded runs are not UNSAT.

## Proposed ACG 3.x protocol (not run)
First reproduce the frozen pilot. Introduce incremental updates, heap ordering, batching, unit propagation and watched literals separately. Compare branching policies within identical propagation architecture. Add CDCL only as a separate stage. Expand to 700 random instances (25 seeds per size/density cell), plus separately reported structured benchmarks. Use independent SAT reference solver and validate witnesses. Compare with MiniSat/Glucose-style engines, reporting decisions, propagations, conflicts, completion, and runtime; do not equate their decision counts with prototype nodes.

Targets: median paired node ratio <=0.25; median guidance overhead <=25% (stretch <=10%); 100% agreement on completed runs; completion at least baseline on identical budget; median paired end-to-end speedup >1. Freeze targets before running. Report completed-pair counts and all censored runs; stratify SAT/UNSAT and size/density; paired bootstrap intervals with actual sample sizes. Do not fit growth rates to truncated data without accounting for censoring. Preserve results regardless of outcome.

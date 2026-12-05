# ACG 4.0 — matched-engine propagation experiment

Frozen historical baseline: commit 9fa1606, tag acg-v3.0-validated. New files only. The shared Python DPLL engine scans clauses for unit propagation, detects conflicts, and branches only on variables in unresolved clauses. Three modes use occurrence counts with majority sign, static signed clause weights 2^-length, or the same static weights plus persistent conflict feedback (activity = .95*activity + .125; polarity penalty += .125). This is not CDCL or watched literals. No novelty or complexity claim.

## Protocol
Reuse Phase 4 manifest as development data, then test 60 new random instances (fixed seeds in benchmark; 16–48 variables, densities 3, 4.26, 5). Three repetitions in included container results, one warmup, shuffled order. Common cooperative 0.25 second deadline and 100000 recursive-visit cap for all three modes. Not a hard OS limit; clause scans/preparation can overrun it. Model validation for SAT; UNSAT agreement with historical Python reference, not certified proofs. No native solver comparison in this experiment. Timing includes preparation and validation; instrumentation disabled. Optional branch_feedback_ms excludes static scoring/preparation and is NOT comparable with historical overhead. The 25% overhead target is unassessed, not achieved. Do not compare runtime directly across environments or budgets. New cases are now development-visible and no longer blind holdout.

## Results
See included raw trials, manifests, and summaries. All 88 development and 60 fresh cases completed in every mode; zero reference disagreements. Adaptive median paired speedup versus conventional 1.117x development and 1.028x fresh. Static 1.027x and 1.047x respectively. Adaptive does not demonstrate consistent superiority over static or fewer decisions. More families, larger inputs, independent proofs, and equal hard wall limits against native solvers are needed.

## Windows commands
From project root:
```
python -m unittest discover -s tests -v
python src/benchmark_acg4.py --manifest results/acg3/phase4_windows_full/instances.json --repeats 5 --output results/acg4/development_windows
python src/benchmark_acg4.py --fresh --repeats 5 --output results/acg4/fresh_windows
```

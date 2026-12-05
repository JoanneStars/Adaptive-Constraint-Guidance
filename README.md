# Adaptive Constraint Guidance (ACG)

**Experimental SAT solving | Applied mathematics | Algorithm engineering**

Adaptive Constraint Guidance is an independent, AI-assisted computational research project investigating mathematical branching heuristics for Boolean satisfiability (SAT). It explores weighted variable importance, polarity separation, unit propagation and conflict feedback using controlled, reproducible experiments.

**Current milestone:** [ACG 4.3 — Holdout validation](https://github.com/JoanneStars/Adaptive-Constraint-Guidance/tree/acg-v4.3-validated)

## Research highlights

- Recursive DPLL search with bitmask-based constraints and unit propagation.
- Matched-engine comparisons that separate branching behavior from implementation costs.
- Dual-channel scoring to prevent polarity cancellation in variable importance.
- Comparisons with static and dynamic occurrence, two-sided Jeroslow–Wang (JW), and a simple MOMS variant.
- Archived raw trials, formula manifests, statistical comparisons and environment metadata.

## ACG 4.3 results

The Windows holdout experiment used 600 generated formulas (595 unique hashes), eight branching strategies and five repetitions, for 24,000 measured runs. Of these, 22,620 completed and agreed with MiniSat reference labels; 1,380 timed out. There were no reported reference disagreements or node-budget failures.

On 200 mixed-length formulas, the frozen static weighted-importance candidate required fewer search nodes than static occurrence on 94 formulas, tied on 53 and required more nodes on 53. The completion-first sign test yielded Holm-adjusted p = 0.009968. The median paired node ratio was 1.000 (descriptive 95% bootstrap CI: 0.933–1.000), and the median paired runtime speedup was 1.043×. The prespecified success criteria were therefore only partially met.

The candidate did not establish an advantage over JW or MOMS on mixed-length formulas. Adaptive feedback did not establish an additional benefit. Dynamic JW and MOMS had favorable completion-first comparisons on uniform 3-SAT; on graph coloring the static candidate performed favorably against these dynamic controls, but static occurrence showed equivalent search behavior on mutually completed cases.

See [findings](research/ACG43_FINDINGS.md), [holdout protocol](research/ACG43_HOLDOUT.md) and [raw results](results/acg43/windows_holdout/).

## Mathematical model

The static candidate separates variable importance from assignment preference:

$$
I_i = \\sum_{C:\\,x_i\\in C\\;\\text{or}\\;\\neg x_i\\in C} 2^{-|C|}
$$

$$
P_i = (N_i^+ - N_i^-)/8
$$

The adaptive variant adds conflict activity to the priority, $Q_i=I_i+A_i$, and conflict-driven polarity penalties to the assignment score. The importance formula is the variable-selection component of two-sided Jeroslow–Wang; no novelty is claimed for it. Both branches remain searchable, so scores guide order rather than prune valid solutions.

## Reproduce the experiment

Python 3.10+ is recommended; the archived Windows holdout used Python 3.13.14. Full validation requires `python-sat` for the MiniSat22 reference.

```sh
python -m pip install python-sat
python -m unittest discover -s tests -v
python src/benchmark_acg43.py --smoke --repeats 2 --output results/acg43/reproduction_smoke
python src/benchmark_acg43.py --repeats 5 --output results/acg43/reproduction_holdout
```

Use new output directories for each run. Defaults: cooperative 0.25-second timeout and 100,000 recursive visits per Python solver run. Runtime and completion can vary by environment. MiniSat is a reference, not a timed competitor in ACG 4.3.

## Repository guide

| Path | Contents |
|---|---|
| `src/acg43.py` | Latest matched-engine solver |
| `src/benchmark_acg43.py` | Holdout generation, trials and statistical analysis |
| `tests/` | Deterministic correctness and equivalence tests |
| `research/` | Protocols, mathematical models and limitations |
| `results/` | Archived experiments and raw data |
| `CHANGELOG.md` | Development history |

Earlier implementations remain available for reproducibility. See [ACG 3.0 Phase 4](research/ACG3_PHASE4.md) for the earlier MiniSat and Glucose timing comparisons, which used different implementation languages and resource limits.

## Research limitations

The holdout is synthetic, not an independent industrial benchmark; smoke cases overlap the full suite. Exact duplicate formulas are excluded from inferential comparisons, but structural correlations may remain. Timeouts are cooperative, reference UNSAT labels are not proof-certified, and paired node ratios exclude incomplete cases. The solver is experimental DPLL, not CDCL. No universal performance advantage, improved worst-case complexity, polynomial-time SAT algorithm or resolution of P versus NP is claimed.

## Author and development

Joanne Jongeling — independent research, with AI-assisted implementation and documentation. See `CITATION.cff` for citation metadata. No software license has been selected; no additional reuse permissions are granted by this README.

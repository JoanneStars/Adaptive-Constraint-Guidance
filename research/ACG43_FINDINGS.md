# ACG 4.3 — Windows holdout findings

Benchmark snapshot: `acg-v4.3-validated` (`3bb9945`). See [protocol](ACG43_HOLDOUT.md) for the frozen experimental design. Data: [`windows_holdout`](../results/acg43/windows_holdout/).

## Integrity audit

The uploaded Windows archive contains 600 manifest entries, 595 unique serialized formula hashes, 24,000 trial rows and 24,000 distinct (instance, mode, repetition) keys. All 600 hashes were recomputed successfully. Status counts: SAT 12,424; UNSAT 10,196; TIMEOUT 1,380. All 22,620 completed rows report reference agreement. These checks do not independently certify UNSAT proofs.

## Primary endpoint

Mixed-length family, `dual_wu_static` vs `count_static`: all 200 formulas mutually completed; 94 wins, 53 losses, 53 ties, zero unresolved. Median paired node ratio 1.000, descriptive bootstrap 95% CI [0.9330357, 1.000]. Two-sided sign p = 0.000906193; Holm p = 0.009968123 across the 15 prespecified comparisons. Median paired speedup 1.043461. The favorable sign test does not imply a strictly favorable median node ratio; prespecified positive criteria were only partially satisfied.

## Additional comparisons

| Family | Candidate vs control | Wins | Losses | Ties | Unresolved | Paired node ratio | Holm p |
|---|---|---:|---:|---:|---:|---:|---:|
| Mixed | Static ACG vs static JW | 48 | 41 | 111 | 0 | 1.000 | 1 |
| Mixed | Static ACG vs dynamic JW | 47 | 61 | 92 | 0 | 1.000 | 1 |
| Mixed | Static ACG vs simple MOMS | 65 | 68 | 67 | 0 | 1.000 | 1 |
| Mixed | Adaptive ACG vs static ACG | 12 | 8 | 180 | 0 | 1.000 | 1 |
| Uniform | Static ACG vs dynamic JW | 48 | 115 | 15 | 22 | 1.185 | 2.066e-6 |
| Uniform | Static ACG vs simple MOMS | 53 | 111 | 13 | 23 | 1.190 | 8.330e-5 |
| Structured | Static ACG vs dynamic JW | 129 | 1 | 62 | 3 | 0.778 | 2.887e-36 |
| Structured | Static ACG vs simple MOMS | 103 | 0 | 89 | 3 | 0.917 | 2.761e-30 |

Wins/losses are completion-first, then node count. Both-incomplete cases are unresolved. Five duplicate structured hashes were excluded from inference. Static ACG and static occurrence tie on all 192 mutually completed unique structured formulas and on all 168 mutually completed uniform formulas. Thus the structured advantage against dynamic controls is not unique to ACG.

## Completion

Across 600 generated cases, fully completed (all five repetitions correct): static ACG 565; adaptive ACG 567; static occurrence 565; adaptive occurrence 564; dynamic occurrence 555; static JW 565; dynamic JW 566; simple MOMS 568.

## Interpretation

Weighted importance has favorable mixed-length search behavior relative to the unweighted occurrence baseline, but the importance formula is established JW variable weighting. No significant distinct benefit over JW or from adaptive feedback was established. The synthetic suite, overlapping smoke subset, possible structural correlations, cooperative deadlines, censored comparisons and uncertified reference labels limit generalization. No claim of novelty, universal superiority or improved asymptotic complexity is warranted.

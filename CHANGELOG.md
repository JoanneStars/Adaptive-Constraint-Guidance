# Changelog

## 4.3 — 2026-12-04
- Frozen weighted-importance candidates; static/dynamic JW and simple MOMS controls.
- Windows holdout: 600 generated formulas, 24,000 measured runs, 22,620 completed with reference agreement and 1,380 timeouts.
- Favorable mixed-length sign test against static occurrence, but median node ratio 1.0; no established advantage over JW or additional benefit from adaptive feedback.
- Benchmark milestone: `acg-v4.3-validated` (`3bb9945`).

## 4.2
- Separate unsigned variable importance and signed assignment preference.
- Factorial weighting and feedback ablation, 15 branching variants.
- Exploratory mixed-length results motivated frozen holdout testing.

## 4.1
- Seven matched branching controls; investigated polarity cancellation.
- Original signed guidance required more search effort than static occurrence on pilot datasets.

## 4.0
- Shared DPLL unit propagation and controlled branching comparisons.

## 3.0
- Incremental scoring, deferred priority maintenance, free-variable lists and branch-specific conflict masks.
- Comparative validation against DPLL, MiniSat and Glucose with documented resource and language differences.
- Benchmark milestone: `acg-v3.0-validated`.

## Repository package
- Archive preserved; added tests, analysis and protocol documentation.

## 2.x (archived)
- Adaptive activity and phase feedback; capped random benchmark and simple DPLL comparator.

## 1.x (archived)
- Local static guidance, exhaustive and backtracking comparisons.

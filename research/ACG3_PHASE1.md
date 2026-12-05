# ACG 3.0 phase 1 — semantics-preserving optimization

Status: experimental candidates, not a general SAT solver or a complexity-class breakthrough. AI-assisted implementation and analysis. Original baseline source and archived Windows data are unchanged.

## Design
For nonempty clauses containing distinct variables, exactly one assignment fails. The difference between the positive and negative satisfying-assignment counts for each variable is +1 or -1 according to the literal sign. The original normalized score is therefore the signed sum of 2^(-clause length), or signed occurrence count / 8 for 3-SAT. The optimized field rejects unsupported clauses rather than silently treating duplicates or empty clauses as valid. The new solver preserves the original adaptive feedback, tie-breaking by lowest variable index, branch order, occurrence order, node cap, and witness check. The scan candidate uses bit iteration and the indexed candidate maintains sorted priority keys with bisect; neither adds propagation or changes search semantics. Multiple implementation changes were tested together, so individual speedup attribution is not established.

## Run
From repository root, Python 3.10+ (standard library only):

```
python -m unittest discover -s tests -v
python src/benchmark_acg3.py --output results/acg3/windows_run_01
```

The output directory must not already exist, to prevent overwriting a prior run. The benchmark uses the original reference solver and fixed 224-case pilot, with 3,000-node cap, and shuffles the four solver execution orders with a fixed seed. It asserts exact equality of status, node count and conflict count for both candidates against original full ACG. It includes all 896 executions in the raw CSV, including budget outcomes. Runtime and overhead measurements include instrumentation and depend on environment. Median paired speedup compares completed runs of each variant with completed original full ACG runs, not DPLL. Median overhead is over all runs. Node ratios compare completed pairs against BT. The benchmark output-path handling was improved after the initial recorded run; the benchmark algorithm itself is unchanged.

## Initial container results (December 4, 2026 Pacific time)

| Variant | Completed | Wrong | Paired BT node ratio | Median overhead | Median paired speedup vs original ACG |
|---|---:|---:|---:|---:|---:|
| Original ACG |154|0|0.202247|68.29%|1.00x|
| ACG3 scan |154|0|0.202247|45.99%|2.44x|
| ACG3 indexed |154|0|0.202247|45.82%|2.41x|

All 224 per-variant search outcomes, counts and conflicts matched the original. The three additional test methods check field equivalence, exact search behavior on 50 generated small cases at three budgets (including exhaustive reference checks), and unsupported inputs. The 25% overhead target was not met. Single-run timing is preliminary; repeat with randomized execution order and independent held-out cases before making broad performance claims. The original DPLL baseline remains stronger in completion; no industrial solver comparison was performed in this phase. The node-ratio estimate is conditional on the 79 completed BT pairs and is subject to censoring. No claims of novelty or P=NP follow from these results.

## Next steps
Profile selection and conflict updates separately, test further optimizations one at a time, repeat timings, and expand to held-out seeds. Compare ACG against alternative branching policies under identical propagation. Do not optimize the overhead fraction by adding unrelated work or removing instrumentation from only one variant. End-to-end runtime, correctness and completion are primary engineering outcomes.

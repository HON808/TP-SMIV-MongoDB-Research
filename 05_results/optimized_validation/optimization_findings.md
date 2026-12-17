# Optimized Incremental Validation (M5-OPT)

## Optimization Techniques

1. Shared accumulator for changed-path detection.
2. Type-safe recursive value comparison.
3. Precomputed exact dependency index.
4. Precomputed prefix dependency index.
5. Preservation of mandatory uniqueness validation.
6. Preservation of profile constraints and full fallback.

## Functional Correctness

- Dependency functional tests: 20/20 passed.
- Incremental functional tests: 18/18 passed.
- Dataset-level equivalence: 1100/1100.
- True positives: 100.
- True negatives: 1000.
- False positives: 0.
- False negatives: 0.
- Accuracy, precision, recall and F1-score: 1.0.

## Rule Execution Results

| Model | Executed Rules |
|---|---:|
| M4 | 9240 |
| Original M5 | 3247 |
| M5-OPT | 3247 |

Rules avoided: 5993
Rule execution reduction: 64.8593%

## Preliminary Performance Results

| Model | Mean Latency (ms) | P95 Latency (ms) |
|---|---:|---:|
| Previous M4 | 0.0677346 | 0.0884 |
| Original M5 | 0.1076235 | 0.2008 |
| Latest M4 | 0.0484435 | 0.0585 |
| M5-OPT | 0.0629633 | 0.1000 |

Observed mean latency reduction: 41.50%
Observed P95 latency reduction: 50.20%

## Interpretation

The optimized implementation preserved the
validation outcomes and selected rule counts
of the original incremental implementation.

The observed latency was lower than that of
the previous incremental implementation.

However, M5-OPT remained slower than M4
in the latest experiment.

## Limitations

The original and optimized measurements were
obtained in separate experimental runs.

Runtime differences cannot be attributed
solely to the optimization without repeated
controlled benchmarking.

Rule execution counts exclude mandatory
profile constraint checks.

The current experiment measures application
validation rather than MongoDB write latency.

## Next Steps

- Controlled repeated performance experiments.
- Component-level ablation study.
- MongoDB update integration.
- Scalability and workload evaluation.

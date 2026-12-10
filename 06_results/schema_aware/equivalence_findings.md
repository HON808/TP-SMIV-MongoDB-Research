# M4 - Heterogeneous Correctness Equivalence

## Configuration

- Baseline: Profile-Aware Full Validator (M3-H)
- Proposed method: Schema-Aware Validator (M4)
- Schema profiles: P01, P02, P03
- Clean documents: 1000
- Corrupted dataset documents: 1000
- Total documents compared: 2000
- Same integrity policies and validation handlers

## Actual Results

| Metric | Clean | Corrupted |
|---|---:|---:|
| Documents | 1000 | 1000 |
| Matching results | 1000 | 1000 |
| Equivalence rate | 100% | 100% |
| M3-H rule dispatches | 9000 | 9000 |
| M4 rule dispatches | 8400 | 8400 |
| M3-H actual executions | 8400 | 8400 |
| M4 actual executions | 8400 | 8400 |
| Dispatches avoided | 600 | 600 |
| Dispatch reduction | 6.67% | 6.67% |
| Errors | 0 | 0 |

## Findings

M4 preserved identical validation decisions and
violation reports across all 2000 tested documents.

M4 avoided 1200 unnecessary rule dispatches across
the two datasets.

## Limitations

- Both methods executed the same applicable handlers.
- Actual handler execution reduction was zero.
- Dispatch reduction does not imply latency reduction.
- MongoDB integration was not evaluated in this test.
- Profile assignments were supplied by a trusted
  experimental manifest.
- JsonCurer schema extraction integration is pending.

## Raw Results

06_results/schema_aware/heterogeneous_equivalence.json

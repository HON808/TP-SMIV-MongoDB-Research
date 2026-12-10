# M4 - Compiled Schema-Aware Validation

## Implementation

- Original JsonCurer aggregated schema extraction
- Aggregated key normalization
- Approved schema compatibility checking
- Schema-to-rule mapping
- Compiled rule plans
- Schema fingerprint verification
- Runtime plan loading and caching

## Actual Results

| Metric | Clean | Corrupted |
|---|---:|---:|
| Documents | 1000 | 1000 |
| Matching results | 1000 | 1000 |
| Equivalence rate | 100% | 100% |
| M3-H rule dispatches | 9000 | 9000 |
| M4 rule dispatches | 8400 | 8400 |
| Actual handler executions | 8400 | 8400 |
| Dispatch reduction | 6.67% | 6.67% |
| Errors | 0 | 0 |

## Preparation Cost

| Profile | Documents | Extraction Time (ms) |
|---|---:|---:|
| P01 | 400 | 1548.7833 |
| P02 | 300 | 1448.0970 |
| P03 | 300 | 779.3459 |

Total extraction time: 3776.2262 ms
Validator initialization time: 2.3466 ms

## Findings

The compiled validator preserved correctness
across all 2000 tested documents.

The framework avoided 1200 unnecessary rule
dispatches without changing applicable handler
execution counts.

## Limitations

- Preparation measurements are single-run results.
- Compilation time has not been measured.
- Dispatch reduction does not imply latency reduction.
- Heterogeneous MongoDB enforcement is pending.
- Incremental validation is pending.
- Schema compatibility does not establish semantic
  correctness without approved integrity rules.

## Raw Results

06_results/schema_aware/compiled_equivalence.json

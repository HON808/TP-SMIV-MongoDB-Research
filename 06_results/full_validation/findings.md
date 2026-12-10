# M3 - Full Multi-Layer Integrity Validation

## Experimental Configuration

- MongoDB: 8.0.40
- PyMongo: 4.18.3
- Active application rules: 9
- Registered rules: 10
- R08 referential integrity: Disabled
- Dataset size: 1000 records per dataset
- Injected violations: 100
- Repetitions: 5 per dataset
- Warm-up: 50 records
- Total measured submissions: 10000
- Total application rule executions: 90000
- Native MongoDB enforcement: Enabled
- Insertion order: Unchanged records first

## Detection Results

| Metric | Clean | Corrupted |
|---|---:|---:|
| Accepted | 1000 | 900 |
| Rejected | 0 | 100 |
| Application rejections | 0 | 100 |
| MongoDB rejections | 0 | 0 |
| TP | 0 | 100 |
| FP | 0 | 0 |
| TN | 1000 | 900 |
| FN | 0 | 0 |
| Precision | N/A | 1.0 |
| Recall | N/A | 1.0 |
| F1-score | N/A | 1.0 |
| Accuracy | 1.0 | 1.0 |

## Performance Results

| Metric | Clean | Corrupted |
|---|---:|---:|
| Mean application latency (ms) | 0.6946 | 0.6275 |
| Mean MongoDB write latency (ms) | 0.7463 | 0.6629 |
| Mean end-to-end latency (ms) | 1.4462 | 1.2289 |
| P95 end-to-end latency (ms) | 2.5081 | 2.0979 |
| Total execution time (ms) | 1456.48 | 1240.74 |
| Throughput (records/sec) | 701.06 | 816.17 |
| Rules executed per record | 9 | 9 |

## Findings

All five injected violation categories were correctly
identified by the application-level validation engine.

All corrupted records were rejected before reaching
the MongoDB write operation.

Full validation introduces additional processing
overhead compared with native MongoDB validation.

The results motivate selective rule execution while
preserving integrity validation correctness.

## Limitations

- Fixed synthetic document schema.
- Sequential insertion workload.
- Controlled insertion order.
- Only five rules evaluated through large-scale injection.
- Referential integrity remains disabled.
- No update or concurrency evaluation yet.
- M2 and M3 require a unified final benchmark harness.

## Raw Results

06_results/full_validation/20261210_162112_357109/

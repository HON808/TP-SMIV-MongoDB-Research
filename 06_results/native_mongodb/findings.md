# M2 - Native MongoDB Validation Findings

## Experimental Configuration

- MongoDB: 8.0.40
- PyMongo: 4.18.3
- Dataset size: 1000 records per dataset
- Injected violations: 100
- Repetitions: 5 per dataset
- Total measured insertion attempts: 10000
- Warm-up: 50 records
- Insertion order: unchanged records first
- Validation level: strict
- Validation action: error

## Detection Results

All five repetitions produced identical detection results.

Clean dataset:
- Accepted: 1000
- Rejected: 0
- False positives: 0
- Accuracy: 100%

Corrupted dataset:
- Accepted: 900
- Rejected: 100
- TP: 100
- FP: 0
- TN: 900
- FN: 0
- Precision: 100%
- Recall: 100%
- F1-score: 100%

## Performance Results

| Metric | Clean | Corrupted |
|---|---:|---:|
| Mean latency (ms) | 0.5604 | 0.5421 |
| P95 latency (ms) | 1.1036 | 0.9893 |
| Total time (ms) | 653.55 | 639.67 |
| Throughput (records/sec) | 1582.33 | 1567.57 |

## Findings

Native MongoDB validation successfully rejected all five
categories of injected integrity violations under the
controlled experimental configuration.

The proposed framework should therefore focus on
validation efficiency while preserving correctness.

## Limitations

- Fixed synthetic schema.
- Controlled insertion order.
- Sequential insertion workload.
- No update or concurrency experiments yet.
- No scalability evaluation yet.
- Overall weighted average and referential integrity
  are outside the current tested rule scope.
- JsonCurer profiling time and MongoDB insertion time
  are not directly comparable.

## Raw Results

See:
06_results/native_mongodb/20261210_161028_397658/

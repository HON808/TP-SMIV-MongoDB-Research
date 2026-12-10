# M4 - Heterogeneous Dataset Correctness Evaluation

## Dataset Configuration

- Clean documents: 1000
- Corrupted dataset documents: 1000
- Modified documents: 100
- Error injection rate: 10%
- Random seed: 42
- P01 documents: 400
- P02 documents: 300
- P03 documents: 300
- Injection categories: 10
- Injected records per category: 10

## Actual Results

| Metric | Clean | Corrupted |
|---|---:|---:|
| Documents | 1000 | 1000 |
| Accepted | 1000 | 900 |
| Rejected | 0 | 100 |
| TP | 0 | 100 |
| FP | 0 | 0 |
| TN | 1000 | 900 |
| FN | 0 | 0 |
| Precision | N/A | 1.0 |
| Recall | N/A | 1.0 |
| F1-score | N/A | 1.0 |
| Accuracy | 1.0 | 1.0 |
| Integrity rules executed | 8400 | 8400 |

## Profile-Level Results

| Profile | Documents | Accepted | Rejected |
|---|---:|---:|---:|
| P01 | 400 | 366 | 34 |
| P02 | 300 | 270 | 30 |
| P03 | 300 | 264 | 36 |

## Findings

All 100 injected invalid records were rejected.
All expected injected rule IDs were detected.
No false positives or false negatives were observed.

The validator executed 8400 integrity rules per
1000-document dataset.

## Limitations

- Application-level validation only.
- Uniqueness checking simulated using Python sets.
- Controlled insertion order.
- Profile enforcement checks excluded from rule counts.
- No measured performance improvement yet.
- Results limited to the tested synthetic workload.

## Raw Results

06_results/schema_aware/heterogeneous_correctness.json

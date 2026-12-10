# M6.2 Heterogeneous Native MongoDB Dataset Validation

## Experimental Configuration

- Run ID: 20261210_171927_440233
- MongoDB version: 8.0.40
- Application validation: disabled
- Validation level: strict
- Validation action: error
- Unique student ID index: enabled
- Schema profiles: P01, P02, P03
- Warm-up: 50 documents
- Repetitions: 1
- Insertion order: unchanged records first

## Actual Results

| Metric | Clean | Corrupted |
|---|---:|---:|
| Submitted | 1000 | 1000 |
| Accepted | 1000 | 900 |
| Rejected | 0 | 100 |
| TP | 0 | 100 |
| TN | 1000 | 900 |
| FP | 0 | 0 |
| FN | 0 | 0 |
| Accuracy | 1.0 | 1.0 |
| Precision | N/A | 1.0 |
| Recall | N/A | 1.0 |
| F1 | N/A | 1.0 |
| Mean latency (ms) | 0.723116 | 0.691001 |
| P95 latency (ms) | 1.414300 | 1.724000 |

## Profile-Level Results

| Profile | Clean accepted | Corrupted accepted | Corrupted rejected |
|---|---:|---:|---:|
| P01 | 400 | 366 | 34 |
| P02 | 300 | 270 | 30 |
| P03 | 300 | 264 | 36 |

## Findings

All 2000 submitted documents received the
expected validation outcome.

All ten injected violation categories achieved
10 out of 10 successful rejections.

Stored document identities matched the accepted
document identities in both collections.

No unexpected validation outcomes or error-code
mismatches were observed.

The results establish a heterogeneous native
MongoDB baseline for subsequent database-level
comparisons.

## Limitations

This experiment evaluates insert operations,
not incremental update operations.

Latency measurements are preliminary because
only one repetition was performed.

Rule-level detection is determined using the
injected ground truth, not custom rule IDs
returned by MongoDB.

The results do not establish correctness for
all possible BSON documents.

Native MongoDB already achieves complete
detection coverage for the tested violations.
The proposed framework must therefore be
evaluated in terms of selective rule execution,
diagnostic reporting and update efficiency.

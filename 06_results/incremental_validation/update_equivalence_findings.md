# M5 - Dataset-Level Update Equivalence

## Experimental Design

- 1000 previously validated heterogeneous documents
- 1000 genuinely modified valid update candidates
- 100 invalid update candidates
- Three approved schema profiles
- Fixed random seed: 42
- Independent updates against a fixed in-memory snapshot
- Alternating M4 and M5 execution order

## Actual Correctness Results

| Metric | Result |
|---|---:|
| Update operations | 1100 |
| Equivalent outcomes | 1100 |
| Correct outcomes | 1100 |
| True Positive | 100 |
| True Negative | 1000 |
| False Positive | 0 |
| False Negative | 0 |
| Precision | 100% |
| Recall | 100% |
| F1-score | 100% |
| Accuracy | 100% |
| Fallback count | 0 |

## Actual Rule Execution Results

| Metric | M4 | M5 |
|---|---:|---:|
| Total rules executed | 9240 | 3247 |
| Mean rules per operation | 8.40 | 2.95 |
| Mean latency (ms) | 0.0677346 | 0.1076235 |
| P95 latency (ms) | 0.0884 | 0.2008 |

Rules avoided: 5993
Rule execution reduction: 64.8593%

## Findings

M5 preserved validation correctness while reducing
integrity rule executions by 64.86%.

However, the preliminary mean validation latency
increased by approximately 58.89%.

The results suggest that change detection and
dependency selection overhead may outweigh the
computational savings for this workload.

Further component-level profiling is required.

## Limitations

- Single-run application-level measurements.
- No actual MongoDB writes were performed.
- Independent operations use a fixed database snapshot.
- Profile checks are excluded from rule execution counts.
- No statistical significance has been established.
- General correctness beyond the tested cases is not proven.

## Next Stage

Profile change detection, dependency lookup and
rule execution separately before optimization.

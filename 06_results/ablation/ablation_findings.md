# Controlled Ablation Experiment

## Experiment Configuration

Run ID: 20261210_170908_557020

- Models: M4, M5, M5-A, M5-B, M5-OPT
- Repetitions: 10
- Operations per model per repetition: 1100
- Warm-up operations: 100
- Total measured executions: 55000
- Total correctness errors: 0
- Total rule selection errors: 0
- Random seed: 42
- Database I/O: Excluded

## Actual Results

| Model | Mean (ms) | SD (ms) | P95 (ms) | Rules/run |
|---|---:|---:|---:|---:|
| M4 | 0.114827 | 0.035026 | 0.18577 | 9240 |
| M5 | 0.182387 | 0.041704 | 0.37075 | 3247 |
| M5-A | 0.174294 | 0.062425 | 0.34114 | 3247 |
| M5-B | 0.164292 | 0.058105 | 0.35423 | 3247 |
| M5-OPT | 0.147343 | 0.031085 | 0.26889 | 3247 |

## Main Findings

1. All five models achieved 100% accuracy
   on the tested workload.

2. All incremental variants produced
   identical rule selections.

3. Incremental validation reduced rule
   executions by 64.86% relative to M4.

4. Detector optimization reduced observed
   mean latency by 4.44% relative to M5.

5. Index optimization reduced observed
   mean latency by 9.92% relative to M5.

6. Combined optimization reduced observed
   mean latency by 19.21% and P95 latency
   by 27.47% relative to M5.

7. M5-OPT retained a mean latency overhead
   of approximately 28.32% relative to M4.

## Interpretation

Selective rule execution reduces redundant
validation work. However, the cost of change
detection and dependency lookup may exceed
the savings for relatively simple documents
and inexpensive validation rules.

## Limitations

The experiment uses fixed document snapshots
and simulated uniqueness lookups.

The 55000 executions represent repeated
measurements of 1100 workload operations,
not 55000 independent documents.

The M4 reference uses SchemaAwareValidator
rather than CompiledSchemaValidator.

A refined experiment will use the compiled
M4 implementation for architectural alignment.

No statistical significance is claimed.

Database-level enforcement and scalability
evaluation remain necessary.

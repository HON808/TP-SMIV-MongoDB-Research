# Optimization and Computational Complexity

## 1. Validation Cost

Full validation executes all applicable rule handlers.

    T_full = SUM(Cost of applicable rules)

Incremental validation introduces additional costs:

    T_incremental =
        Change detection cost
        + Dependency lookup cost
        + Cost of selected rules

These expressions describe application rule selection
and execution rather than complete database latency.

## 2. Efficiency Condition

Incremental validation is beneficial when the cost
of avoided rule execution exceeds the additional
change detection and dependency lookup overhead.

## 3. Optimization Variants

| Model | Change Detector | Dependency Index |
|---|---|---|
| M5 | Original | Original |
| M5-A | Optimized | Original |
| M5-B | Original | Optimized |
| M5-OPT | Optimized | Optimized |

## 4. Controlled Compiled Ablation Results

| Model | Mean Latency (ms) |
|---|---:|
| M4 | 0.093321 |
| M5 | 0.160343 |
| M5-A | 0.148968 |
| M5-B | 0.113841 |
| M5-OPT | 0.141033 |

The compiled ablation benchmark evaluates
application-level validation without MongoDB I/O.

M5-B achieved the lowest observed mean latency
among the incremental variants.

M4 achieved the lowest observed mean latency overall.

## 5. Document Complexity

Change detection overhead depends on document size,
nesting and the location of changed array elements.

For a scalar array comparison, an early mismatch
may permit early termination.

A mismatch near the end, or an unchanged array,
may require traversal of the entire array.

This does not establish constant-time complexity
for complete nested document comparison.

## 6. End-to-End Performance

Database operation latency also includes:

- Previous document retrieval.
- Trusted state verification.
- Application validation.
- Validation token generation.
- MongoDB write and enforcement.

Observed database timing variability can influence
the relative end-to-end performance of models.

## 7. Conclusion

The proposed framework reduces redundant rule
execution while preserving tested correctness.

Performance improvements remain dependent on
workload characteristics and processing overhead.

No universal latency improvement is claimed.

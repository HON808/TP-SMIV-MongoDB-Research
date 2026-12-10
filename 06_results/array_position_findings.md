# M6.7.1 Array Position Sensitivity Analysis

## Experiment Scope

Two complementary experiments were conducted:

1. Application-level array position sensitivity.
2. Isolated change detector microbenchmark.

## Correctness

- Application-level operations: 43,200
- Application-level correctness errors: 0
- Detector operations: 240,000
- Detector correctness errors: 0
- Total measured operations: 283,200

## Application-Level Findings

M5-OPT achieved lower mean latency than M4 for
course-name modifications at all tested positions
under the 10x and 50x complexity factors.

The largest observed improvement was 26.40%
for the 10x last-element course-name update.

However, M4 achieved lower mean latency for all
nine score-modification conditions.

Incremental validation therefore provides
workload-dependent rather than universal
performance improvements.

## Detector Findings

For arrays containing 1000 elements:

| Position | Original (us) | Optimized (us) |
|---|---:|---:|
| First | 3.1872 | 4.6630 |
| Middle | 180.2862 | 176.7797 |
| Last | 365.6449 | 349.5811 |
| Unchanged | 342.1609 | 379.1120 |

Both detectors demonstrated position-sensitive
comparison costs consistent with early termination.

The optimized detector was not universally faster
than the original detector.

## Complexity Analysis

For an array containing n scalar elements with
the first modification at zero-based index k:

C(n,k) = k + 1

First-element comparison: O(1)
Middle-element comparison: O(n)
Last-element comparison: O(n)
Unchanged array comparison: O(n)

These bounds apply to individual array comparisons,
not complete document validation.

## Performance Variability

M5 recorded an unusually high mean latency of
22.940774 ms during repetition 5 of the 10x
middle-element course-name condition.

The observation is retained in the raw results.
Its underlying cause has not been established.

## Limitations

- Application-level experiments used valid updates.
- Database I/O and trusted-state overhead were excluded.
- Short arrays may have overlapping position definitions.
- The microbenchmark used fixed scalar arrays.
- Repeated operations are not independent experiments.
- Statistical significance has not yet been established.
- Application-level position effects were not monotonic.

## Result Directories

array_position_sensitivity/20261210_175950_391013

array_detector_microbenchmark/20261210_180207_416886

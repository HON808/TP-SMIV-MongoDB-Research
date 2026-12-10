# M6.6 End-to-End Benchmark and Tail Latency Analysis

## Experimental Configuration

- MongoDB 8.0.40
- Seven validation configurations
- Five repetitions per configuration
- 100 warm-up operations per model per run
- 1000 initial documents
- 1100 measured updates per run
- 38500 total measured operations

## Correctness

- Correct operations: 38500/38500
- Correctness errors: 0
- Persistence errors: 0
- Accuracy, precision, recall and F1: 1.0
- Application rule reduction: 64.8593%

## Mean End-to-End Latency

M2-H: 1.877237 ms
M3-H: 3.702441 ms
M4: 3.446405 ms
M5: 3.161718 ms
M5-A: 3.349857 ms
M5-B: 3.496047 ms
M5-OPT: 3.067761 ms

## Stage-Level Findings

M5-OPT reduced observed mean end-to-end
latency by 10.99% compared with M4.

However, its application validation latency
was approximately 11.64% higher than M4.

The end-to-end improvement was substantially
influenced by database write latency variation.

## Tail Latency Findings

Three operations exceeded 1000 ms:

- M3-H run 5: 2570.4175 ms
- M5-B run 5: 2490.7017 ms
- M4 run 4: 2465.4277 ms

Their dominant measured stages were validation,
document read and database write, respectively.

The underlying causes were not established.

## Sensitivity Analysis

Excluding one maximum observation per model
changes the mean latency ranking.

M4 adjusted mean: approximately 2.9987 ms
M5-OPT adjusted mean: approximately 3.0591 ms

This diagnostic analysis does not replace
the original experimental results.

## Conclusion

Selective validation preserved correctness
and reduced application rule executions.

A consistent application latency advantage
has not yet been demonstrated.

Further document complexity, update scope
and scalability experiments are required.

All original observations are retained.

# M6.7 Document Complexity and Break-even Analysis

## Experiment status

- Run ID: 20261210_175050_061640
- Models: M4, M5, M5-B, M5-OPT
- Complexity factors: 1, 5, 10, 25, 50
- Update scenarios: U1-U5
- Repetitions: 5
- Measured operations: 60000
- Correctness errors: 0

## Main findings

1. All measured valid updates passed correctness
   and expected rule-selection verification.

2. For metadata updates, M5-OPT achieved mean
   latency reductions of 28.98% and 46.21%
   at 25x and 50x complexity respectively.

3. M5-OPT outperformed M4 in all five repetitions
   for metadata updates at 25x and 50x complexity.

4. M5-B achieved a 17.63% mean latency reduction
   for course-name updates at 10x complexity,
   outperforming M4 in all five repetitions.

5. M5-B achieved the largest observed aggregate
   reduction of 49.07% for club updates at 5x.
   However, M4 exhibited a large latency spike
   and M5-B was faster in only three repetitions.

6. Score updates remained slower under all
   incremental configurations at every tested
   complexity level.

7. Broad updates generally offered no consistent
   performance advantage because all applicable
   rules were selected.

## Interpretation

Incremental validation efficiency depends on
document complexity, update scope, rule cost,
and change-detection overhead.

The number of selected rules alone is insufficient
to predict latency improvement.

The observed mean crossover for M5-OPT metadata
updates lies between the tested 1x and 5x levels.
A consistent observed advantage was demonstrated
at 25x and 50x across five repetitions.

## Limitations

- Application-only benchmark without MongoDB I/O.
- Valid updates only.
- Fixed in-memory uniqueness snapshot.
- Synthetic expansion of existing documents.
- First-element array modifications.
- Different profile composition for club updates.
- Timing variability and occasional latency spikes.
- No statistical significance claim at this stage.
- Exact break-even threshold has not been established.
- Results do not establish end-to-end MongoDB speedup.

## Future work

Evaluate array modification position sensitivity,
database scalability, resource utilization,
independent schema calibration, and adaptive
full-versus-incremental validation selection.

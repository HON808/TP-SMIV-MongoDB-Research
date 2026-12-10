# Experimental Results

This directory contains the recorded experimental evidence supporting TP-SMIV.

## 1. Primary Results

| Experiment | Research Purpose | Directory |
|---|---|---|
| JsonCurer baseline | Research gap verification | [Baseline](baseline/) |
| Repeated baseline | Baseline profiling performance | [Repeated Baseline](baseline_repeated/) |
| Schema-aware validation | Applicable rule selection | [Schema-Aware](schema_aware/) |
| Incremental validation | Correctness and rule reduction | [Incremental](incremental_validation/) |
| Compiled ablation | Optimization contribution | [Ablation](ablation_compiled/) |
| MongoDB end-to-end | Practical database performance | [End-to-End](mongodb_end_to_end/) |
| Document complexity | Performance trade-offs | [Complexity](document_complexity/) |

## 2. Main Report Evidence

### Baseline Evaluation

- [Clean Results](baseline/clean_1000_results.json)
- [Corrupted Results](baseline/corrupted_1000_results.json)
- [Repeated Summary](baseline_repeated/baseline_summary.csv)

### Schema-Aware Rule Profiling

- [Heterogeneous Correctness](schema_aware/heterogeneous_correctness.json)
- [Heterogeneous Equivalence](schema_aware/heterogeneous_equivalence.json)
- [Compiled Equivalence](schema_aware/compiled_equivalence.json)

### Incremental Validation

- [Update Equivalence Summary](incremental_validation/update_equivalence_summary.json)
- [Update Equivalence Findings](incremental_validation/update_equivalence_findings.md)

### Controlled Ablation

- [Aggregate Summary](ablation_compiled/20261210_171201_344113/aggregate_summary.csv)
- [Repeated Results](ablation_compiled/20261210_171201_344113/per_run_summary.csv)

### MongoDB End-to-End Performance

- [Aggregate Summary](mongodb_end_to_end/20261210_173734_321312/aggregate_summary.csv)
- [Repeated Results](mongodb_end_to_end/20261210_173734_321312/per_run_summary.csv)
- [Tail Latency](mongodb_end_to_end/20261210_173734_321312/tail_latency_summary.csv)

### Document Complexity

- [Aggregate Summary](document_complexity/20261210_175050_061640/aggregate_summary.csv)
- [Complexity Findings](document_complexity/complexity_findings.md)

## 3. Supplementary Evidence

| Directory | Purpose |
|---|---|
| [Native MongoDB](native_mongodb/) | Initial native validation benchmark |
| [Full Validation](full_validation/) | Initial application validation benchmark |
| [Optimized Validation](optimized_validation/) | Optimization correctness verification |
| [Initial Ablation](ablation/) | Earlier comparative experiment |
| [MongoDB Integration](mongodb_integration/) | Functional and concurrency verification |
| [Array Position](array_position_sensitivity/) | Detailed update-position sensitivity |
| [Detector Microbenchmark](array_detector_microbenchmark/) | Isolated detector evaluation |

Supplementary experiments are retained for transparency and reproducibility. They do not all require separate discussion in the main report.

## 4. Result Interpretation

- JsonCurer batch profiling latency is not directly comparable to MongoDB single-update latency.
- Rule dispatch reduction differs from actual handler execution reduction.
- Correctness findings apply to the tested datasets and integrity policies.
- Repeated operations are not independent experimental repetitions.
- Performance outliers remain in the recorded results.
- Observed performance differences do not establish statistical significance.
- Reduced rule execution does not guarantee reduced overall latency.

## 5. Unfinished Evaluation

Exploratory database population scalability preparation was archived locally.

No completed database population scalability benchmark is included.

Document complexity experiments evaluate document structure and array size rather than database collection population.

## 6. Reproducibility

Raw results, configurations, per-run summaries and implementation scripts are retained where available.

See the [Main README](../README.md) for setup and execution instructions.

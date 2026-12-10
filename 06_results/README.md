# Experimental Results Guide

This directory contains the experimental evidence
supporting the TP-SMIV research framework.

The results are organized into primary research
evidence and supplementary evaluations.

## 1. Primary Research Results

These results support the main methodology and
Results and Discussion sections of the research report.

| Experiment | Research Purpose | Result Directory |
|---|---|---|
| JsonCurer baseline | Research gap verification | [Baseline](baseline/) |
| Repeated baseline | Baseline profiling performance | [Repeated Baseline](baseline_repeated/) |
| Schema-aware validation | Profile-aware rule selection | [Schema-Aware](schema_aware/) |
| Incremental validation | Correctness and rule reduction | [Incremental Validation](incremental_validation/) |
| Controlled ablation | Optimization component contribution | [Compiled Ablation](ablation_compiled/20261210_171201_344113/) |
| MongoDB benchmark | Practical database performance | [End-to-End](mongodb_end_to_end/20261210_173734_321312/) |
| Document complexity | Performance trade-offs | [Document Complexity](document_complexity/) |

## 2. Main Result Files

### Baseline Evaluation

- [Clean Dataset Results](baseline/clean_1000_results.json)
- [Corrupted Dataset Results](baseline/corrupted_1000_results.json)

### Schema-Aware Validation

- [Heterogeneous Correctness](schema_aware/heterogeneous_correctness.json)
- [Schema-Aware Equivalence](schema_aware/heterogeneous_equivalence.json)
- [Compiled Plan Equivalence](schema_aware/compiled_equivalence.json)

### Incremental Validation

- [Update Equivalence Summary](incremental_validation/update_equivalence_summary.json)
- [Update Equivalence Findings](incremental_validation/update_equivalence_findings.md)

### Controlled Ablation

- [Aggregate Results](ablation_compiled/20261210_171201_344113/aggregate_summary.csv)
- [Per-Run Results](ablation_compiled/20261210_171201_344113/per_run_summary.csv)
- [Experiment Configuration](ablation_compiled/20261210_171201_344113/experiment_config.json)

### MongoDB End-to-End Benchmark

- [Aggregate Results](mongodb_end_to_end/20261210_173734_321312/aggregate_summary.csv)
- [Per-Run Results](mongodb_end_to_end/20261210_173734_321312/per_run_summary.csv)
- [Tail Latency Results](mongodb_end_to_end/20261210_173734_321312/tail_latency_summary.csv)
- [Experiment Configuration](mongodb_end_to_end/20261210_173734_321312/experiment_config.json)

## 3. Supplementary Experimental Evidence

The following evaluations are retained for transparency,
implementation verification, and further investigation.

They are not all required for the main research report.

| Directory | Purpose |
|---|---|
| [Native MongoDB](native_mongodb/) | Initial native validation benchmark |
| [Full Validation](full_validation/) | Initial full validation benchmark |
| [Optimized Validation](optimized_validation/) | Optimization development |
| [Initial Ablation](ablation/) | Earlier controlled comparison |
| [MongoDB Integration](mongodb_integration/) | Functional, trusted-state and concurrency tests |
| [Array Position Sensitivity](array_position_sensitivity/) | Detailed update-position sensitivity |
| [Detector Microbenchmark](array_detector_microbenchmark/) | Isolated change detection performance |

## 4. Exploratory and Unfinished Evaluation

The Exploratory database scalability preparation
directory contains controlled dataset preparation
for collection population scalability.

Dataset preparation does not constitute a completed
MongoDB scalability benchmark.

No database performance claims are made from these
preparation results.

## 5. Interpretation Guidelines

- Compare latency only between compatible workloads.
- JsonCurer batch profiling latency is not directly
  comparable to MongoDB single-update latency.
- Rule dispatch reduction and handler execution
  reduction are different measurements.
- Correctness results apply to the tested datasets
  and controlled integrity violations.
- Repeated operations within a benchmark are not
  independent experimental repetitions.
- Performance outliers are retained in the raw results.
- Observed performance differences do not establish
  statistical significance.

## 6. Reproducibility

Raw results, experiment configurations, per-run
summaries, and implementation scripts are retained
where available.

Refer to the [Main Repository README](../README.md)
for environment setup and experiment commands.


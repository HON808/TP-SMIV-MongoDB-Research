# Experimental Evaluation

## Main Experiments

| Script | Purpose |
|---|---|
| run_compiled_ablation.py | Evaluate optimization component contributions |
| run_mongodb_end_to_end.py | Evaluate integrated MongoDB update performance |
| run_document_complexity.py | Evaluate document complexity trade-offs |

## Supplementary Experiments

| Script | Purpose |
|---|---|
| run_controlled_ablation.py | Earlier application-level ablation |
| prepare_array_position.py | Prepare array-position workloads |
| run_array_position_sensitivity.py | Evaluate changed array positions |
| run_detector_microbenchmark.py | Evaluate isolated change detection |
| analyse_tail_latency.py | Investigate latency variability |

## Evaluation Metrics

- Precision, recall and F1-score.
- Validation equivalence.
- Rule dispatch counts.
- Rule handler execution counts.
- Mean latency and P95 latency.
- Standard deviation across repeated runs.
- Effective operation rate.
- Document complexity sensitivity.

## Reproduction

Follow the setup and execution instructions in the [Main README](../README.md).

Execute scripts from the repository root using the configured Python environment.

Use dedicated research database collections.

Preserve existing recorded results before rerunning scripts that write to fixed output paths.

## Recorded Results

See the [Experimental Results Guide](../06_results/README.md).

Database population scalability was not completed.

Document complexity evaluation is not equivalent to database population scalability.

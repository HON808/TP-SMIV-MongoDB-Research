# Experimental Evaluation

This directory contains the main experimental scripts
used to evaluate TP-SMIV.

## Main Experiments

| Script | Purpose |
|---|---|
| run_compiled_ablation.py | Evaluate optimization component contributions |
| run_mongodb_end_to_end.py | Evaluate MongoDB update performance and write correctness |
| run_document_complexity.py | Evaluate document complexity trade-offs |
| analyse_tail_latency.py | Investigate end-to-end latency variability |

## Execution

Run from the repository root using PowerShell.

```powershell
.\.venv\Scripts\python.exe 04_experiments/run_compiled_ablation.py

.\.venv\Scripts\python.exe 04_experiments/run_mongodb_end_to_end.py

.\.venv\Scripts\python.exe 04_experiments/run_document_complexity.py
```

Use dedicated research database collections.
Preserve original results before rerunning experiments.

## Evaluation Metrics

- Precision, recall and F1-score
- Validation equivalence
- Rule dispatch counts
- Rule handler execution counts
- Mean latency and P95 latency
- Standard deviation across repeated runs
- Write correctness
- Document complexity sensitivity

## Experimental Evidence

- [Recorded Results](../05_results/)
- [Execution Evidence](../06_evidence/)
- [Main README](../README.md)

Document complexity evaluation does not represent
database population scalability.

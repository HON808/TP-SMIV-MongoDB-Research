# Baseline Reproduction: JsonCurer

## Original Research

JsonCurer: Data Quality Management for JSON Based on an
Aggregated Schema.

- Publication: IEEE Transactions on Visualization
  and Computer Graphics
- DOI: https://doi.org/10.1109/TVCG.2024.3388556
- Paper: https://dwe.ng/pdf/jsoncurer.pdf
- Repository: https://github.com/changevis/JsonCurer

## Purpose

The original implementation is retained to investigate
schema extraction and schema-based data quality detection.

The baseline evaluation establishes the motivation for
application-specific integrity validation and incremental
rule selection in MongoDB.

## Repository Contents

| Component | Purpose |
|---|---|
| JsonCurer | Original source code retained as a Git submodule |
| run_baseline.py | Automated baseline evaluation |
| requirements.txt | Original baseline dependencies |

## Reproduction Scope

The reproduction focuses on the available academic
dataset containing 52 student documents and controlled
synthetic datasets derived from its document structure.

The complete set of published JsonCurer case studies
has not been reproduced.

## Baseline Procedure

1. Load the JSON dataset.
2. Extract the aggregated schema.
3. Execute the original issue detection functions.
4. Record detected issue categories and counts.
5. Measure schema extraction and issue detection time.
6. Compare detected issues with injected violations.

The repeated baseline evaluation uses five runs for
each synthetic dataset.

## Observed Research Gap

Under the tested configuration, JsonCurer reported
inconsistent data types and missing keys.

However, explicit detection of the injected score-range,
weighted-average and student-identifier uniqueness
violations was not observed.

These observations motivate application-specific
structural, domain, semantic and entity integrity rules.

Aggregate issue counts are not equivalent to
record-level precision or recall.

## Reused and Proposed Components

Reused:

- Original aggregated schema extraction.
- Original schema-based issue detection.

Proposed:

- Approved schema profiles and compiled rule mappings.
- Application-specific integrity rules.
- Nested field-path dependency indexing.
- Incremental validation.
- MongoDB integrity enforcement.

## Experimental Evidence

- ../05_results/baseline/
- ../05_results/baseline_repeated/

The original JsonCurer implementation remains subject
to its original licensing terms.

## Source Configuration and Reproducibility

| Item | Configuration |
|---|---|
| Original repository | https://github.com/changevis/JsonCurer |
| Upstream commit | ba735095e381b465df49e8616649c4c5f4d9f0e7 |
| Licence | Apache License 2.0 |
| Integration method | Git submodule |
| Dictionary similarity | 0.5 |
| Array similarity | 0.5 |
| Python | 3.10.11 |
| Dependencies | requirements.txt |

The original implementation is maintained separately from the proposed framework.

Complete source equivalence verification has not been established.

The reproduction focuses on selected academic-case behaviour rather than all published case studies.

## Reproduction Instructions

Refer to the installation instructions in the main repository README.

The original JsonCurer source is available through the pinned Git submodule.

The automated baseline script is run_baseline.py.

Recorded baseline results are retained in the 05_results directory.


## Execution Command

Run from the repository root after installing dependencies:

~~~powershell
.\.venv\Scripts\python.exe 01_baseline/run_baseline.py
~~~

The script evaluates both homogeneous synthetic datasets
using five repetitions per dataset.

Reproduction output directory: 05_results/reproduction_runs/baseline_reproduction/<RUN_ID>/

Each reproduction run uses a unique timestamped output directory. Original results remain in baseline_repeated/.


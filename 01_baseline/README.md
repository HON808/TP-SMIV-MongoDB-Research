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
| original_source.md | Source attribution and version information |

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

- ../06_results/baseline/
- ../06_results/baseline_repeated/

The original JsonCurer implementation remains subject
to its original licensing terms.

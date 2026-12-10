\# Original Baseline Framework: JsonCurer



\## Research Paper



Title: JsonCurer: Data Quality Management for JSON Based on an Aggregated Schema



Publication: IEEE Transactions on Visualization and Computer Graphics



DOI: https://doi.org/10.1109/TVCG.2024.3388556



Paper: https://dwe.ng/pdf/jsoncurer.pdf



Source code: https://github.com/changevis/JsonCurer



\## Purpose of Baseline Reproduction



JsonCurer is adopted to investigate the capabilities and limitations of aggregated schema-based JSON data quality detection.



\## Reused Components



\- Aggregated schema generation

\- Existing JSON data quality issue detection

\- Original academic dataset for preliminary investigation



\## Baseline Configuration



\- Dictionary similarity threshold: 0.5

\- Array similarity threshold: 0.5

\- Python environment: Python 3.10



\## Our Research Contributions



\- Controlled synthetic dataset generation

\- Integrity violation injection

\- Ground-truth annotation

\- Automated baseline benchmarking

\- Proposed schema-aware integrity validation

\- Nested field-path dependency-based rule selection

\- MongoDB integrity enforcement

\- Comparative experimental evaluation



\## Reproducibility Information



\- Original repository: https://github.com/changevis/JsonCurer

\- Upstream commit: ba735095e381b465df49e8616649c4c5f4d9f0e7

\- Software licence: Apache License 2.0

\- Integration method: Git submodule

\- Submodule directory: 01\_baseline/JsonCurer

\- Dictionary similarity threshold: 0.5

\- Array similarity threshold: 0.5

\- Python environment: Python 3.10

\- Dependency versions: Pending documentation

\- Source code equivalence verification: In progress



The upstream framework is maintained separately from the research group's implementation to preserve attribution and support reproducible experimentation.


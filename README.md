# TP-SMIV: A Two-Phase Schema-Aware Incremental Multi-Layer Integrity Validation Framework for Nested JSON Documents in MongoDB

SEG2102 Database Management Systems | Sunway University | 2026

## 1. Project Overview

TP-SMIV addresses redundant integrity validation in nested JSON
documents stored in MongoDB. Inspired by JsonCurer, the framework
combines schema-aware rule selection and dependency-based incremental
validation to reduce unnecessary rule processing while preserving
validation correctness.

The framework complements MongoDB native validation rather than
replacing it.

## 2. Proposed Framework

- **Phase 1 — Schema-Aware Rule Profiling (SRP):**
  Identifies approved schema profiles and compiles applicable
  integrity rules.

- **Phase 2 — Incremental Multi-Layer Validation (IMV):**
  Uses a Nested Field-Path Dependency Index (NFDI) to identify
  affected rules during document updates.

- **MongoDB Integration:**
  Combines application-level validation, native database constraints,
  trusted validation state and revision-conditional writes.

### Compared Methods

| Model | Description |
|---|---|
| M1 | Original JsonCurer |
| M2-H | MongoDB native heterogeneous validation |
| M3-H | Full multi-layer validation |
| M4 | Schema-aware full validation |
| M5 | Dependency-based incremental validation |
| M5-A | Change detector optimization |
| M5-B | Dependency index optimization |
| M5-OPT | Combined incremental optimization |

## 3. Repository Structure

| Directory | Description |
|---|---|
| [01_baseline](01_baseline/) | Original JsonCurer and baseline reproduction |
| [02_datasets](02_datasets/) | Synthetic datasets, generators and ground truth |
| [03_proposed_framework](03_proposed_framework/) | Framework implementation and MongoDB integration |
| [04_experiments](04_experiments/) | Comparative benchmarks and experimental scripts |
| [05_results](05_results/) | Original and reproduced experimental results |
| [06_evidence](06_evidence/) | Actual execution screenshots and research figures |

### Datasets

The experiments use homogeneous and heterogeneous synthetic
academic JSON documents derived from the JsonCurer case structure.

Each corrupted dataset contains 1,000 documents, including
100 intentionally modified records. The heterogeneous dataset
contains three approved schema profiles.

The heterogeneous generation process uses random seed 42.
The homogeneous datasets are retained as fixed experimental inputs.

See the [Dataset Guide](02_datasets/README.md).

## 4. Experimental Environment

| Component | Specification |
|---|---|
| Operating system | Windows 11 (64-bit) |
| Processor | Intel Core i5-1135G7 |
| RAM | Approximately 7.8 GB |
| Python | 3.10.11 |
| MongoDB | Community Server 8.0.40 |
| PyMongo | 4.18.3 |
| Deployment | Local standalone MongoDB |

The JsonCurer baseline uses five repetitions and dictionary
and array similarity thresholds of 0.5.

Upstream JsonCurer commit:
ba735095e381b465df49e8616649c4c5f4d9f0e7.

## 5. Installation and Execution

### Installation

Install Git, Python 3.10 and MongoDB Community Server.

```powershell
git clone --recurse-submodules https://github.com/HON808/TP-SMIV-MongoDB-Research.git
cd TP-SMIV-MongoDB-Research

py -3.10 -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r 01_baseline/requirements.txt
```

Ensure MongoDB is running at mongodb://127.0.0.1:27017.

```powershell
Get-Service MongoDB
.\.venv\Scripts\python.exe 03_proposed_framework/mongodb/test_connection.py
```

### Baseline and Comparative Benchmarks

Run from the repository root.

```powershell
# JsonCurer baseline
.\.venv\Scripts\python.exe 01_baseline/run_baseline.py

# Native MongoDB validation
.\.venv\Scripts\python.exe 03_proposed_framework/mongodb/run_native_experiment.py

# Full application validation
.\.venv\Scripts\python.exe 03_proposed_framework/run_full_experiment.py

# Application-only compiled ablation
.\.venv\Scripts\python.exe 04_experiments/run_compiled_ablation.py

# MongoDB end-to-end benchmark
.\.venv\Scripts\python.exe 04_experiments/run_mongodb_end_to_end.py

# Document complexity benchmark
.\.venv\Scripts\python.exe 04_experiments/run_document_complexity.py
```

New benchmark outputs are saved in
`05_results/reproduction_runs/` using timestamped directories.

### Correctness and Equivalence Tests

```powershell
.\.venv\Scripts\python.exe 03_proposed_framework/test_heterogeneous_dataset.py
.\.venv\Scripts\python.exe 03_proposed_framework/test_heterogeneous_equivalence.py
.\.venv\Scripts\python.exe 03_proposed_framework/test_compiled_equivalence.py
.\.venv\Scripts\python.exe 03_proposed_framework/test_update_equivalence.py
.\.venv\Scripts\python.exe 03_proposed_framework/test_optimized_update_equivalence.py
```

Use a dedicated research database. Some functional tests write
to fixed output paths; preserve recorded results before rerunning.

Additional instructions are available in the individual folder READMEs.

## 6. Key Experimental Results

The original experiments conducted on 10 December 2026 demonstrated:

| Evaluation | Observed Result |
|---|---|
| Heterogeneous validation | 100% precision, recall and F1-score under tested conditions |
| Schema-aware rule dispatches | 9,000 to 8,400 (6.67% reduction) |
| Incremental rule executions | 9,240 to 3,247 (64.86% reduction) |
| Update validation equivalence | 1,100 out of 1,100 matching decisions |
| MongoDB end-to-end evaluation | 38,500 measured operations with zero observed correctness or persistence errors |

### Original MongoDB End-to-End Performance

| Method | Mean Latency (ms) | Mean P95 (ms) |
|---|---:|---:|
| M2-H | 1.877 | 3.547 |
| M3-H | 3.702 | 5.901 |
| M4 | 3.446 | 5.887 |
| M5 | 3.162 | 6.320 |
| M5-OPT | 3.068 | 5.930 |

Schema-aware profiling reduced rule dispatches without reducing
actual handler executions in the M3-H versus M4 comparison.

Incremental validation reduced handler executions, but lower
rule-processing effort does not guarantee lower latency.
MongoDB native validation remained the fastest overall method
in the original end-to-end benchmark.

### Limitations

- Controlled synthetic datasets and local MongoDB deployment.
- Selected JsonCurer functionality reproduced.
- No completed database population scalability benchmark.
- Statistical significance of performance differences not established.
- Performance benefits depend on document complexity and update type.

## 7. Research Evidence and Reproducibility

- [Original Experimental Results](05_results/README.md):
  primary results used in the research report.
- [Reproduction Results](05_results/reproduction_20261218/):
  experiments conducted on 18 December 2026.
- [Execution Evidence](06_evidence/README.md):
  actual code execution screenshots and research figures.

Original and reproduction results are retained separately.
Runtime measurements may vary between executions.

The original research version is preserved under
[original-experiments-d9e0234](https://github.com/HON808/TP-SMIV-MongoDB-Research/tree/original-experiments-d9e0234).

## Acknowledgment

This research acknowledges the original JsonCurer authors and
the open-source technologies used in the implementation.

JsonCurer remains subject to its original licensing terms.

Original repository: https://github.com/changevis/JsonCurer

Original publication: https://doi.org/10.1109/TVCG.2024.3388556

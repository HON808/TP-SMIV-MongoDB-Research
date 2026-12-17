# TP-SMIV: Schema-Aware Incremental Integrity Validation in MongoDB

**Design and Evaluation of a Schema-Aware Incremental Integrity Validation Framework for Nested JSON Documents in MongoDB**

## 1. Research Overview

TP-SMIV (Two-Phase Schema-Aware Multi-Layer Integrity
Validation) is a research framework designed to reduce
redundant integrity validation in heterogeneous JSON
documents while preserving validation correctness.

The framework extends schema-based data quality profiling
through application-specific integrity rules, schema-aware
rule selection, nested field-path dependency indexing,
and incremental validation.

MongoDB is used as the NoSQL database platform for
implementation, integrity enforcement, and experimental
evaluation.

## 2. Research Motivation

Flexible document schemas in NoSQL databases allow
heterogeneous document structures. However, structural
data quality checks alone may not explicitly enforce
application-specific domain, semantic, and entity
integrity constraints.

Furthermore, repeatedly executing all applicable
validation rules after a localized document update
may introduce unnecessary computational overhead.

This research investigates whether schema-aware and
dependency-based rule selection can reduce redundant
validation work without compromising tested integrity
correctness.

## 3. Base Research

This study builds upon:

**JsonCurer: Data Quality Management for JSON Based
on an Aggregated Schema**

- Publication: IEEE Transactions on Visualization
  and Computer Graphics
- DOI: https://doi.org/10.1109/TVCG.2024.3388556
- Paper: https://dwe.ng/pdf/jsoncurer.pdf
- Original repository:
  https://github.com/changevis/JsonCurer

The original JsonCurer implementation is retained as
a Git submodule for baseline reproduction and aggregated
schema extraction.

This research reproduces selected baseline behaviour
using the available academic dataset and extends the
approach through MongoDB-based integrity validation.

The complete set of published JsonCurer case studies
has not been reproduced.

## 4. Proposed Framework

TP-SMIV consists of two phases and three principal
technical components.

```mermaid
flowchart TD
    A[Reference JSON Documents] --> B[JsonCurer Schema Extraction]

    subgraph P1[Phase 1: Schema Preparation]
        B --> C[Approved Schema Profiles]
        C --> D[Schema-Aware Rule Profiling]
        D --> E[Compiled Rule Plans]
        E --> F[Nested Field-Path Dependency Index]
    end

    subgraph P2[Phase 2: Runtime Validation]
        G[Insert or Update Request] --> H{Trusted Previous State?}
        H -->|No| I[Full Applicable Validation]
        H -->|Yes| J[Change Detection]
        J --> K[Affected Rule Selection]
        F --> K
        K --> L[Incremental Multi-Layer Validation]
        I --> M[Integrity Validation Result]
        L --> M
        M --> N{Valid?}
        N -->|No| O[Reject and Report Violations]
        N -->|Yes| P[MongoDB Native Enforcement]
        P --> Q[Database Write Result]
    end

    E --> I
```

### 4.1 Schema-Aware Rule Profiling (SRP)

Maps aggregated schema information to approved document
profiles and determines the applicable integrity rules
for each profile.

### 4.2 Nested Field-Path Dependency Index (NFDI)

Establishes mappings between nested document fields
and their dependent validation rules.

### 4.3 Incremental Multi-Layer Validation (IMV)

Identifies changed document fields and executes affected
rules together with mandatory integrity checks.

Full applicable validation is used when the previous
validation state cannot be trusted.

### 4.4 MongoDB Integration

The framework integrates application-level validation
with MongoDB native enforcement:

- JSON Schema validation
- Query expression validation
- Unique indexes
- HMAC-based validation state verification
- Revision-based optimistic concurrency control

## 5. Integrity Validation Scope

| Integrity Layer | Validation Scope |
|---|---|
| Structural | Required fields, data types and schema constraints |
| Domain | Score ranges and positive credit values |
| Semantic | Weighted averages and related array consistency |
| Entity | Unique student identifiers |

Referential integrity is reserved for future extension
and is not enabled in the evaluated implementation.

## 6. Experimental Datasets

| Dataset | Size | Purpose |
|---|---:|---|
| Original academic dataset | 52 documents | Baseline reproduction |
| Homogeneous synthetic dataset | 1,000 clean and 1,000 corrupted | Initial validation evaluation |
| Heterogeneous synthetic dataset | 1,000 clean and 1,000 corrupted | Main framework evaluation |

The synthetic datasets contain controlled integrity
violations with recorded ground truth.

### Heterogeneous Schema Profiles

| Profile | Documents | Course Categories | Applicable Rules |
|---|---:|---:|---:|
| P01 - Standard | 400 | 6 | 9 |
| P02 - Academic Only | 300 | 6 | 7 |
| P03 - Partial | 300 | 3 | 9 |

The profiles represent approved variations in nested
academic document structures.

## 7. Comparative Methods

| Model | Description |
|---|---|
| M1 | Original JsonCurer |
| M2-H | MongoDB native heterogeneous validation |
| M3-H | Full multi-layer validation |
| M4 | Schema-aware full validation |
| M5 | Dependency-based incremental validation |
| M5-OPT | Optimized incremental validation |

M5-A and M5-B are retained as supporting ablation
variants for evaluating individual optimization
components.

## 8. Key Experimental Results

### 8.1 Integrity Validation Effectiveness

The heterogeneous dataset evaluation demonstrated:

- 1,000 out of 1,000 clean documents accepted.
- 100 out of 100 injected invalid documents detected.
- Zero observed false positives and false negatives.

The evaluated methods achieved 100% precision, recall,
and F1-score under the tested controlled conditions.

### 8.2 Schema-Aware Rule Selection

| Method | Rule Dispatches | Handler Executions |
|---|---:|---:|
| M3-H | 9,000 | 8,400 |
| M4 | 8,400 | 8,400 |

Schema-aware rule profiling reduced rule dispatches
by 6.67% while maintaining equivalent validation results.

The number of actual handler executions was unchanged
in this comparison.

### 8.3 Incremental Validation Efficiency

| Method | Executed Rules per 1,100 Updates |
|---|---:|
| M4 | 9,240 |
| M5 | 3,247 |
| M5-OPT | 3,247 |

Incremental validation reduced handler executions by
64.86%, avoiding 5,993 rule executions per workload
while preserving tested validation correctness.

### 8.4 MongoDB End-to-End Performance

The end-to-end benchmark evaluated 38,500 measured
update operations across seven model configurations.

No correctness or persistence errors were observed.

Selected results:

| Method | Mean Latency (ms) | SD of Run Means (ms) | Mean P95 (ms) |
|---|---:|---:|---:|
| M2-H | 1.877 | 0.261 | 3.547 |
| M3-H | 3.702 | 1.076 | 5.901 |
| M4 | 3.446 | 1.178 | 5.887 |
| M5 | 3.162 | 0.256 | 6.320 |
| M5-OPT | 3.068 | 0.395 | 5.930 |

M5-OPT achieved a lower observed mean end-to-end
latency than the full application-level validation
baseline.

However, MongoDB native validation remained the fastest
overall method under the tested workload.

Stage-level analysis also identified database timing
variability as an important influence on the observed
end-to-end results.

### 8.5 Component Evaluation

The controlled compiled ablation study examined the
contributions of change detection and dependency index
optimization.

The optimized dependency index produced the lowest
observed mean application-validation latency among
the incremental variants in that experiment.

The combined optimization was not universally faster.

### 8.6 Performance Trade-offs

Document complexity experiments demonstrated that
incremental validation benefits depend on:

- Document structure and array size.
- Number and cost of affected validation rules.
- Change detection overhead.
- Dependency lookup overhead.

The proposed framework reduces redundant rule execution,
but this does not guarantee lower latency for every
workload.

## 9. Repository Structure

```text
TP-SMIV-MongoDB-Research/
|-- 01_baseline/
|-- 02_datasets/
|-- 03_proposed_framework/
|-- 04_experiments/
|-- 05_results/
|-- 06_evidence/
|-- README.md
|-- requirements.txt
|-- .gitignore
|-- .gitmodules
```

- [Experimental Results](05_results/README.md)
- [Execution Evidence](06_evidence/README.md)

## 10. Experimental Environment

| Component | Specification |
|---|---|
| Operating System | Windows 11 |
| Processor | Intel Core i5-1135G7 |
| Usable RAM | Approximately 7.8 GB |
| Python | 3.10.11 |
| MongoDB | Community Server 8.0.40 |
| PyMongo | 4.18.3 |
| Deployment | Local standalone MongoDB |
| Random Seed | 42 |

## 11. Installation

### Prerequisites

- Git
- Python 3.10
- MongoDB Community Server
- PowerShell on Windows

### Clone Repository

```powershell
git clone --recurse-submodules https://github.com/HON808/TP-SMIV-MongoDB-Research.git

cd TP-SMIV-MongoDB-Research
```

If the repository has already been cloned:

```powershell
git submodule update --init --recursive
```

### Create Python Environment

```powershell
py -3.10 -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt

.\.venv\Scripts\python.exe -m pip install -r 01_baseline/requirements.txt
```

### Verify MongoDB

Ensure that MongoDB is running locally at:

```text
mongodb://127.0.0.1:27017
```

```powershell
Get-Service MongoDB

.\.venv\Scripts\python.exe 03_proposed_framework/mongodb/test_connection.py
```

## 12. Reproducing Main Experiments

Run commands from the repository root.

### Heterogeneous Dataset Correctness

```powershell
.\.venv\Scripts\python.exe 03_proposed_framework/test_heterogeneous_dataset.py
```

### Schema-Aware Validation Equivalence

```powershell
.\.venv\Scripts\python.exe 03_proposed_framework/test_heterogeneous_equivalence.py

.\.venv\Scripts\python.exe 03_proposed_framework/test_compiled_equivalence.py
```

### Incremental Validation Equivalence

```powershell
.\.venv\Scripts\python.exe 03_proposed_framework/test_update_equivalence.py
```

### Controlled Ablation Study

```powershell
.\.venv\Scripts\python.exe 04_experiments/run_compiled_ablation.py
```

### MongoDB End-to-End Benchmark

```powershell
.\.venv\Scripts\python.exe 04_experiments/run_mongodb_end_to_end.py
```

### Document Complexity Evaluation

```powershell
.\.venv\Scripts\python.exe 04_experiments/run_document_complexity.py
```

Database benchmarks should be executed using a dedicated
local research database rather than a production database.

Some functional test scripts write to fixed result paths.
Preserve the original experimental outputs before rerunning.

Measured performance may vary across hardware,
operating systems, database configurations, and
background workloads.

## 13. Research Limitations

- The evaluation primarily uses controlled synthetic data.
- Baseline reproduction covers selected JsonCurer behaviour.
- The experiments use a local single-machine MongoDB deployment.
- Independent schema calibration has not been completed.
- Database population scalability beyond the main tested
  workload has not been benchmarked.
- CPU and memory utilization have not been comprehensively
  evaluated.
- Statistical significance of observed performance
  differences has not been established.
- Incremental validation does not universally outperform
  full or native database validation.

## 14. Data Availability and Reproducibility

The repository retains the framework implementation,
synthetic datasets, ground truth, experimental scripts,
configuration files, and recorded results.

Supporting experiments and earlier development
evaluations are retained for research transparency.

Original third-party datasets remain subject to their
respective licensing and privacy requirements.

## 15. Research Context

SEG2102 Database Management Systems

Sunway University

Academic Research Project, 2026

## Acknowledgment

This research acknowledges the original JsonCurer
authors and the open-source technologies used in the
implementation and evaluation.

JsonCurer is retained under its original licensing terms.


## Detailed Research Documentation

| Section | Documentation |
|---|---|
| Baseline Reproduction | [Baseline Guide](01_baseline/README.md) |
| Dataset Preparation | [Dataset Guide](02_datasets/README.md) |
| Proposed Framework | [Framework Guide](03_proposed_framework/README.md) |
| Schema-Aware Rule Profiling | [SRP](03_proposed_framework/docs/01_Schema_Aware_Rule_Profiling.md) |
| Nested Field-Path Dependency Index | [NFDI](03_proposed_framework/docs/02_Nested_Field_Path_Dependency_Index.md) |
| Incremental Multi-Layer Validation | [IMV](03_proposed_framework/docs/03_Incremental_Multi_Layer_Validation.md) |
| MongoDB Implementation | [Database Guide](03_proposed_framework/mongodb/README.md) |
| Experimental Procedure | [Experiment Guide](04_experiments/README.md) |
| Experimental Results | [Results Guide](05_results/README.md) |

## Detailed Experimental Environment

# Experimental Environment

## Hardware

* CPU: 11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz
* Physical cores: 4
* Logical processors: 8
* RAM: 7.8 GB

## Software

* Operating system: Microsoft Windows 11 Home Single Language
* OS version: 10.0.26300
* Architecture: 64-bit
* Python: Python 3.10.11

## Baseline Configuration

* Framework: JsonCurer
* Upstream commit: ba735095e381b465df49e8616649c4c5f4d9f0e7
* Dictionary similarity: 0.5
* Array similarity: 0.5
* Repetitions: 5
* Deployment: Local machine
* Timing method: time.perf\_counter()

## Dependencies

See 01\_baseline/requirements.txt.

## Database Environment

MongoDB server installation and connection completed.

Native MongoDB validation and integrated TP-SMIV validation have been implemented and evaluated.

## MongoDB Configuration

* MongoDB version: 8.0.40
* PyMongo version: 4.18.3
* Deployment: Local MongoDB Community Server
* Host: 127.0.0.1
* Port: 27017
* Connection method: PyMongo



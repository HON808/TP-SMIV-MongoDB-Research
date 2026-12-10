# Proposed TP-SMIV Framework

TP-SMIV stands for Two-Phase Schema-Aware Multi-Layer Integrity Validation.

## 1. Research Objective

Reduce redundant integrity validation for nested JSON documents while preserving correctness under approved integrity policies.

## 2. Framework Architecture

~~~mermaid
flowchart TD
    subgraph P1[Phase 1: Schema Preparation]
        A[Reference JSON Documents] --> B[Aggregated Schema Extraction]
        B --> C[Approved Schema Profiles]
        C --> D[Schema-Aware Rule Profiling]
        D --> E[Compiled Rule Plans]
        E --> F[Nested Field-Path Dependency Index]
    end

    subgraph P2[Phase 2: Runtime Validation]
        G[Insert or Update Request] --> H{Trusted Previous State?}
        H -->|No| I[Full Applicable Validation]
        H -->|Yes| J[Changed Field Detection]
        J --> K[Affected Rule Selection]
        F --> K
        K --> L[Incremental Validation]
        I --> M{Valid?}
        L --> M
        M -->|Yes| N[MongoDB Native Enforcement]
        M -->|No| O[Structured Error Report]
    end

    E --> I
~~~

## 3. Principal Components

| Component | Purpose | Technical Guide |
|---|---|---|
| SRP | Determine applicable integrity rules | [Schema-Aware Rule Profiling](docs/01_Schema_Aware_Rule_Profiling.md) |
| NFDI | Map changed nested fields to affected rules | [Dependency Index](docs/02_Nested_Field_Path_Dependency_Index.md) |
| IMV | Execute affected and mandatory rules | [Incremental Validation](docs/03_Incremental_Multi_Layer_Validation.md) |

## 4. Comparative Implementations

| Model | Description | Implementation |
|---|---|---|
| M3 | Full application validation | full_validator.py |
| M3-H | Profile-aware full validation | profile_aware_full_validator.py |
| M4 | Compiled schema-aware validation | compiled_schema_validator.py |
| M5 | Incremental validation | incremental_validator.py |
| M5-A | Optimized change detector | detector_optimized_validator.py |
| M5-B | Optimized dependency index | index_optimized_validator.py |
| M5-OPT | Combined optimization | optimized_incremental_validator.py |

The earlier schema_aware_validator.py implementation is retained for experimental reproducibility.

## 5. MongoDB Integration

Application validation is integrated with MongoDB native constraints, unique indexes, trusted-state verification and revision-based conditional writes.

See [MongoDB Implementation](../04_mongodb/README.md).

## 6. Experimental Evidence

See the [Experimental Results Guide](../06_results/README.md).

## 7. Multi-Layer Integrity Rule Registry

## Purpose

The rule registry defines application-specific
integrity policies for nested academic documents.

## Integrity Rules

| ID | Layer | Constraint | Status |
|---|---|---|---|
| R01 | Structural | secScore must be numeric | Enabled |
| R02 | Structural | Required club field must exist | Enabled |
| R03 | Domain | Scores must be between 0 and 100 | Enabled |
| R04 | Semantic | Weighted score must be correct | Enabled |
| R05 | Entity | Student identifier must be unique | Enabled |
| R06 | Domain | Credits must be positive | Enabled |
| R07 | Semantic | Related course arrays must have equal lengths | Enabled |
| R08 | Referential | Course references must exist in a catalogue | Disabled |
| R09 | Structural | Student identifier must be a string | Enabled |
| R10 | Structural | Club must be an array | Enabled |

## Weighted Score Validation

The expected category weighted score is calculated as:

    Weighted Score = SUM(score * credit) / SUM(credit)

The stored secScore is compared with the calculated
weighted score using the configured numerical tolerance.

## Profile Constraints

| ID | Constraint |
|---|---|
| SP01 | Required profile fields |
| SP02 | Prohibited club field |
| SP03 | Courses object structure |
| SP04 | Required course categories |
| SP05 | Unexpected course categories |

Profile constraints are evaluated separately from
the application rule-handler execution counts.

## Structured Error Reporting

Validation reports identify information such as:

- Rule identifier.
- Integrity layer.
- Affected field path.
- Validation message.
- Expected value or condition.
- Actual value.

## Implementation

- rule_registry.py
- validation_rules.py
- error_report.py
- profile_constraints.py

## Scope Limitation

The rule registry represents the academic application
scenario used in this study.

Referential integrity is disabled because an
authoritative course catalogue is not available.

The overall_points field is not covered by a
dedicated enabled semantic validation rule.

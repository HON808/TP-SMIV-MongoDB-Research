# Proposed TP-SMIV Framework

TP-SMIV stands for Two-Phase Schema-Aware Multi-Layer
Integrity Validation.

## Research Objective

Reduce redundant application-level integrity validation
for nested JSON documents while preserving validation
correctness under defined integrity policies.

## Framework Architecture

```mermaid
flowchart TD
    A[Reference JSON Documents] --> B[Aggregated Schema Extraction]
    B --> C[Approved Schema Profiles]
    C --> D[Schema-Aware Rule Profiling]
    D --> E[Compiled Rule Plans]
    E --> F[Dependency Index]

    G[Document Update] --> H[Previous State Verification]
    H --> I{Trusted State?}
    I -->|Yes| J[Changed Field Detection]
    I -->|No| K[Full Applicable Validation]
    J --> L[Affected Rule Selection]
    F --> L
    L --> M[Incremental Validation]
    K --> N[Validation Result]
    M --> N
    N --> O{Valid?}
    O -->|Yes| P[MongoDB Enforcement]
    O -->|No| Q[Structured Error Report]

## 5.2 SRP — Schema-Aware Rule Profiling

```powershell
Write-ResearchDoc "03_proposed_framework/docs/01_Schema_Aware_Rule_Profiling.md" @'
# Schema-Aware Rule Profiling (SRP)

## 1. Motivation

Heterogeneous JSON documents may follow different
approved structures.

Executing or dispatching rules that do not apply
to a document profile introduces unnecessary work.

## 2. Objective

Determine applicable integrity rules using aggregated
schema information and approved schema profiles.

## 3. Inputs

- Reference JSON documents.
- Aggregated schema information.
- Approved schema profile definitions.
- Application-specific integrity rule registry.

## 4. Processing

1. Group reference documents by approved profile.
2. Extract aggregated schemas using JsonCurer.
3. Normalize observed nested field paths.
4. Map observed fields to approved rule dependencies.
5. Verify profile compatibility.
6. Compile the applicable rule plan.

Observed schema frequency does not independently
determine whether a field is mandatory.

Integrity requirements are defined by approved policies.

## 5. Profile Definitions

| Profile | Applicable Rules |
|---|---|
| P01 | R01 R02 R03 R04 R05 R06 R07 R09 R10 |
| P02 | R01 R03 R04 R05 R06 R07 R09 |
| P03 | R01 R02 R03 R04 R05 R06 R07 R09 R10 |

P02 excludes the club-related rules because its
approved structure prohibits the club field.

Separate profile constraints enforce this prohibition.

## 6. Algorithm

    INPUT: Aggregated schema S, approved profile P
    INPUT: Integrity rule registry R

    Verify compatibility between S and P
    Initialize applicable rule plan A

    FOR each enabled rule r in R:
        IF r applies to P:
            Map required field dependencies
            Add r to A

    RETURN compiled rule plan A

## 7. Implementation Components

- schema_profiler.py
- profile_constraints.py
- schema_rule_mapper.py
- Aggregated schema inspection components.
- Compiled rule-plan loading and validation components.
- schema_profiles/compiled/

## 8. Experimental Results

| Method | Rule Dispatches | Handler Executions |
|---|---:|---:|
| M3-H | 9000 | 8400 |
| M4 | 8400 | 8400 |

Dispatch reduction:

    (9000 - 8400) / 9000 * 100 = 6.67%

The actual number of handler executions remains
unchanged in this comparison.

The heterogeneous equivalence evaluation produced
matching results for 2000 document evaluations.

## 9. Limitations

Schema profiling requires approved profile definitions.

Schema changes may require regeneration and
verification of compiled rule plans.

Independent schema calibration is outside the
completed experimental scope.

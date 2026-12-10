# MongoDB Integration and Integrity Enforcement

## 1. Purpose

Integrate the application-level TP-SMIV framework
with MongoDB native integrity enforcement.

## 2. Validation Architecture

```mermaid
flowchart TD
    A[Update Request] --> B[Retrieve Previous Document]
    B --> C[Verify Revision and Validation State]
    C --> D[Full or Incremental Validation]
    D --> E{Valid?}
    E -->|No| F[Reject Request]
    E -->|Yes| G[Generate Updated Validation Token]
    G --> H[Revision-Conditional MongoDB Write]
    H --> I[Native Constraints and Unique Index]
    I --> J[Write Result]
Write-ResearchDoc "07_visualisation/README.md" @'
# Research Visualisation

## Purpose

This directory contains or is reserved for figures
supporting the research report.

All quantitative figures must be derived from
recorded experimental results.

## Planned Research Figures

| Figure | Description | Evidence Source |
|---|---|---|
| Fig. 1 | Proposed framework architecture | Framework documentation |
| Fig. 2 | Schema-aware rule dispatch comparison | schema_aware |
| Fig. 3 | Incremental rule execution reduction | incremental_validation |
| Fig. 4 | MongoDB end-to-end latency | mongodb_end_to_end |
| Fig. 5 | Controlled ablation comparison | ablation_compiled |
| Fig. 6 | Document complexity trade-offs | Complexity results |

## Figure Preparation Guidelines

- Clearly label axes and measurement units.
- Identify the compared models.
- Use consistent model names.
- Include variability where available.
- Distinguish measured results from illustrations.
- Do not fabricate missing experimental measurements.

The figure list represents the planned report
visualisations, not confirmation that all image
files have already been generated.

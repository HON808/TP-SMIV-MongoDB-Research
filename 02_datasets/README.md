# Research Datasets

## Overview

The datasets support controlled evaluation of
TP-SMIV for nested academic JSON documents.

The document structure is based on the academic
case available in the original JsonCurer repository.

## Dataset Summary

| Dataset | Documents | Purpose |
|---|---:|---|
| Original academic dataset | 52 | Baseline investigation |
| Homogeneous clean | 1000 | Initial correctness evaluation |
| Homogeneous corrupted | 1000 | Controlled integrity violations |
| Heterogeneous clean | 1000 | Schema-aware validation |
| Heterogeneous corrupted | 1000 | Main correctness evaluation |

Each corrupted synthetic dataset contains 900 unchanged
documents and 100 intentionally modified documents.

## Dataset Organization

- [Original Data Source](original/README.md)
- [Homogeneous Synthetic Dataset](synthetic/README.md)
- [Heterogeneous Synthetic Dataset](heterogeneous/README.md)

## Document Structure

The academic document structure includes:

- Student identifier.
- Birth year, month and day.
- Club information.
- Nested course categories.
- Course names, scores and credits.
- Category-level weighted scores.
- Overall academic points.

The proposed framework validates the fields defined
in the enabled integrity rule registry.

Not every field in the original document is covered
by an application-specific integrity rule.

## Dataset Preparation Scripts

| Script | Purpose |
|---|---|
| generate_test.py | Preliminary controlled modifications |
| generate_heterogeneous.py | Heterogeneous dataset generation |

The existing homogeneous datasets are retained as
experimental artifacts.

The heterogeneous generation procedure uses a
controlled random seed of 42.

## Ground Truth

Ground truth records identify intentionally injected
violations, their affected fields and modified values.

These records provide the reference for evaluating
detection correctness.

## Data Ethics

Synthetic records are used for the main evaluation.

The original academic dataset is referenced through
the original research repository rather than
redistributed separately without verification of
its privacy and licensing conditions.

## Limitations

The datasets represent controlled academic scenarios.

The results do not establish generalization to every
JSON document structure or application domain.

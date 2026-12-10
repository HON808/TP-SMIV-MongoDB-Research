# Heterogeneous Synthetic Dataset

## Purpose

This dataset evaluates schema-aware and incremental
integrity validation across different approved
document structures.

## Files

| File | Contents |
|---|---|
| clean_heterogeneous_1000.json | 1000 clean documents |
| corrupted_heterogeneous_1000.json | 1000 documents including 100 modified records |
| ground_truth_heterogeneous_1000.json | Injected violation records |
| profile_manifest_1000.json | Document-to-profile assignments |

## Schema Profiles

| Profile | Documents | Course Categories | Club Policy | Applicable Rules |
|---|---:|---:|---|---:|
| P01 | 400 | 6 | Required | 9 |
| P02 | 300 | 6 | Prohibited | 7 |
| P03 | 300 | 3 | Required | 9 |

P02 represents an academic-only document profile.

P03 represents a partial academic document profile
containing three approved course categories.

## Dataset Generation

The heterogeneous dataset is derived from the
homogeneous synthetic academic dataset.

The generation procedure uses a random seed of 42.

Documents are assigned to approved schema profiles,
and their structures are adjusted accordingly.

The generation script is:

../generate_heterogeneous.py

## Injected Violations

| Rule | Violation | Modified Documents |
|---|---|---:|
| R01 | Incorrect weighted-score data type | 10 |
| R02 | Missing required club field | 10 |
| R03 | Score outside permitted range | 10 |
| R04 | Incorrect weighted average | 10 |
| R05 | Duplicate student identifier | 10 |
| R06 | Invalid course credit value | 10 |
| R07 | Inconsistent course array lengths | 10 |
| R09 | Incorrect student identifier type | 10 |
| SP02 | Prohibited club field | 10 |
| SP04 | Missing required course category | 10 |
| Total | | 100 |

Each intentionally modified document is associated
with a recorded injected violation.

## Profile Manifest

The manifest identifies the approved profile
associated with each document.

It allows evaluation of schema-specific rules without
assuming that every document must have the same
structure.

## Experimental Usage

This dataset supports:

- Schema-aware rule profiling.
- Compiled rule-plan validation.
- Full and incremental validation equivalence.
- MongoDB native heterogeneous validation.
- Controlled ablation experiments.
- End-to-end database update benchmarks.

## Calibration Limitation

The clean reference documents used for schema
extraction overlap with the evaluation dataset.

Independent schema calibration is not evaluated
in the current research scope.

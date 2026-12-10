# Homogeneous Synthetic Dataset

## Purpose

This dataset supports the initial comparison between
JsonCurer, MongoDB native validation and application-level
multi-layer integrity validation.

The documents follow a consistent academic schema.

## Files

| File | Contents |
|---|---|
| clean_1000.json | 1000 clean synthetic documents |
| corrupted_1000.json | 900 unchanged and 100 modified documents |
| ground_truth_1000.json | Records of injected violations |

## Document Characteristics

- Consistent academic document structure.
- Six nested course categories.
- Student identifiers.
- Course names, scores and credits.
- Computed category-level weighted scores.

## Injected Integrity Violations

| Rule | Violation | Modified Documents |
|---|---|---:|
| R01 | Incorrect secScore data type | 20 |
| R02 | Missing club field | 20 |
| R03 | Score outside permitted range | 20 |
| R04 | Incorrect weighted average | 20 |
| R05 | Duplicate student identifier | 20 |
| Total | | 100 |

## Ground Truth Structure

The ground truth includes information such as:

- record_index
- original_studentId
- rule_id
- field_path
- original_value
- injected_value

Duplicate identifier violations may implicate both
the modified document and an existing document.

The injected violation count refers to intentionally
modified documents.

## Evaluation Usage

The clean dataset establishes expected valid behaviour.

The corrupted dataset tests whether validation methods
detect the injected integrity violations.

These files are retained as fixed experimental inputs.

## Reproducibility Note

The exact standalone generator for the original
homogeneous dataset has not been confirmed in the
current repository.

The generated datasets and ground truth are retained
so that the reported experiments can be repeated
using the same inputs.

# Multi-Layer Integrity Rule Registry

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

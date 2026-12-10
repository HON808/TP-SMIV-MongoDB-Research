# M5 - Incremental Multi-Layer Validation

## Implementation

- Recursive document change detection
- Nested field-path dependency selection
- Selective integrity rule execution
- Mandatory external uniqueness validation
- Mandatory profile constraint checking
- Conservative full validation fallback

## Actual Functional Results

| Metric | Result |
|---|---:|
| Functional tests | 18 |
| Passed | 18 |
| Failed | 0 |
| Correctness equivalence | 100% |
| Incremental cases | 14 |
| Full fallback cases | 4 |

## Findings

Incremental validation produced identical
violation reports to full validation across
all 18 functional test cases.

R05 was executed on every update to protect
external uniqueness constraints.

Full fallback was correctly triggered when
prior validity, schema profile or policy
could not be trusted.

## Limitations

- Functional tests do not establish general correctness.
- MongoDB update integration is pending.
- Runtime performance improvement is not yet established.
- Referential integrity R08 remains disabled.
- Profile constraint checks are excluded from rule counts.

## Raw Results

06_results/incremental_validation/incremental_functional_tests.json

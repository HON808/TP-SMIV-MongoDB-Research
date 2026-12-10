# M4 - Heterogeneous Schema Functional Testing

## Configuration

- Approved profiles: P01, P02, P03
- P01: Six course categories, nine applicable rules
- P02: Six course categories, seven applicable rules
- P03: Three course categories, nine applicable rules
- Additional schema enforcement: SP01-SP05
- Total functional tests: 10

## Results

- Passed: 10
- Failed: 0
- Functional test pass rate: 100%
- P02 integrity rule reduction: 22.22%

## Findings

The schema-aware validation engine successfully
distinguished approved heterogeneous document structures
from structural integrity violations.

P02 documents were validated using seven applicable
integrity rules instead of nine.

P03 documents were validated using three approved
course categories instead of six.

Missing required fields, forbidden fields, unapproved
course categories and incorrect weighted scores were
successfully detected in the tested cases.

## Limitations

- Functional testing only.
- Profile assignments supplied externally by test scripts.
- No large-scale heterogeneous dataset evaluation yet.
- No MongoDB heterogeneous schema enforcement yet.
- Profile enforcement checks are excluded from the
  reported integrity rule execution count.
- No measured latency improvement yet.
- Overall weighted average is not currently validated.

## Raw Results

06_results/schema_aware/profile_functional_tests.json

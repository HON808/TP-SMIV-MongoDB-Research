# M6.1 Heterogeneous Native MongoDB Validation

## Configuration

- MongoDB Community: 8.0.40
- Database: tp_smiv_research
- Collection: students_heterogeneous
- Validation level: strict
- Validation action: error
- Policy version: TP-SMIV-v1
- Supported profiles: P01, P02, P03
- Unique student ID index: enabled
- Run ID: 20261210_171733_907942

## Actual Functional Results

| Category | Tests | Passed |
|---|---:|---:|
| Valid profiles | 3 | 3 |
| Integrity rules | 9 | 9 |
| Additional schema constraints | 4 | 4 |
| Metadata constraints | 5 | 5 |
| Total | 21 | 21 |

- Failed tests: 0
- Valid documents accepted: 3
- Invalid documents rejected: 18
- Stored documents: 3
- MongoDB error 121: 17
- MongoDB error 11000: 1

## Findings

The heterogeneous native MongoDB validator
successfully enforced the tested structural,
domain, semantic, entity and schema-profile
constraints across three approved profiles.

All tests were executed directly through
MongoDB without application-level validation.

The results establish a database enforcement
foundation for subsequent comparisons between
native-only, full application validation and
incremental application validation.

## Limitations

Functional tests do not establish correctness
for all possible BSON documents.

Metadata validity does not establish trusted
validation provenance.

Atomic revision checking and concurrent update
protection have not yet been implemented.

Referential integrity rule R08 remains disabled.

Overall weighted average validation is outside
the current active rule scope.

Database-level performance improvement has not
yet been established.

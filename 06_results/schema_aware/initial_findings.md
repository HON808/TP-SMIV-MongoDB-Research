# M4 - Initial Correctness Equivalence Test

## Configuration

- Approved schema profile: P01
- Active rules: 9
- Clean documents: 1000
- Corrupted documents: 1000
- Total documents compared: 2000
- Uniqueness checking: Python set
- Controlled insertion order: Unchanged records first

## Results

| Metric | Clean | Corrupted |
|---|---:|---:|
| Documents tested | 1000 | 1000 |
| Matching results | 1000 | 1000 |
| Accepted | 1000 | 900 |
| Rejected | 0 | 100 |
| Mismatches | 0 | 0 |
| Ground truth errors | 0 | 0 |
| Equivalence rate | 100% | 100% |

## Findings

The schema-aware validator produced identical validation
decisions and violation reports to the full validator
for all 2000 tested documents.

## Limitations

- Only the P01 schema profile was evaluated.
- Both methods executed all nine active rules.
- No rule reduction or performance improvement was measured.
- MongoDB integration was not evaluated in this test.
- Heterogeneous schema validation remains to be implemented.

## Raw Results

06_results/schema_aware/equivalence_test.json

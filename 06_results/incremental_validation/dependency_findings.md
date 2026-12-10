# M5 - Dependency Index and Change Detection

## Implementation

- Nested field-path dependency index
- JsonCurer-derived compiled rule mappings
- Ancestor-descendant path matching
- Recursive document change detection
- Conservative array-level change detection
- Missing field and null distinction
- Type-sensitive change detection

## Actual Functional Results

- Dependency selection tests: 13/13
- Change detection tests: 7/7
- Total tests: 20/20
- Success rate: 100%

## Rule Selection Results for P01

| Changed Field | Full Rules | Selected Rules | Potential Reduction |
|---|---:|---:|---:|
| Club | 9 | 2 | 77.78% |
| Scores | 9 | 3 | 66.67% |
| Credits | 9 | 3 | 66.67% |
| Weighted score | 9 | 2 | 77.78% |
| Student ID | 9 | 2 | 77.78% |
| Course names | 9 | 1 | 88.89% |
| Entire category | 9 | 5 | 44.44% |
| Entire courses | 9 | 5 | 44.44% |
| Multiple fields | 9 | 5 | 44.44% |
| No changes | 9 | 0 | 100% |
| Root replacement | 9 | 9 | 0% |

## Limitations

- Rule selection counts are not execution measurements.
- Profile constraints must always be checked.
- Dependency completeness requires source-code auditing.
- Incremental correctness equivalence is pending.
- MongoDB update integration is pending.
- The dependency index uses path overlap scanning.
- No runtime performance improvement has been established.

## Raw Results

06_results/incremental_validation/dependency_functional_tests.json

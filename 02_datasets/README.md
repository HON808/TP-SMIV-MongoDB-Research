# Research Datasets

## 1. Dataset Overview

The research evaluates nested academic JSON documents based on the document structure of the original JsonCurer academic case.

| Dataset | Documents | Purpose |
|---|---:|---|
| Original academic dataset | 52 | Preliminary baseline investigation |
| Homogeneous clean | 1000 | Initial validation evaluation |
| Homogeneous corrupted | 1000 | Controlled integrity violations |
| Heterogeneous clean | 1000 | Schema-aware validation |
| Heterogeneous corrupted | 1000 | Main framework evaluation |

Each corrupted synthetic dataset contains 900 unchanged documents and 100 intentionally modified documents.

## 2. Original Academic Dataset

Source: https://github.com/changevis/JsonCurer

Paper: https://dwe.ng/pdf/jsoncurer.pdf

DOI: https://doi.org/10.1109/TVCG.2024.3388556

The original dataset contains 52 nested academic student records.

It is referenced through the original repository rather than separately redistributed without verification of applicable privacy and licensing conditions.

## 3. Document Structure

| Attribute | Description |
|---|---|
| studentId | Student identifier |
| birth_year | Birth year |
| birth_month | Birth month |
| birth_day | Birth day |
| club | Student club information |
| courses | Nested course categories |
| courseNames | Course names |
| scores | Academic scores |
| credits | Course credits |
| secScore | Category weighted score |
| overall_points | Overall academic information |

Not every attribute is covered by an enabled integrity rule.

Missing or null values are not automatically considered violations without an applicable policy.

## 4. Homogeneous Synthetic Dataset

Directory: [synthetic](synthetic/)

| File | Contents |
|---|---|
| clean_1000.json | 1000 clean documents |
| corrupted_1000.json | 1000 documents including 100 modified records |
| ground_truth_1000.json | Injected violation records |

All documents follow a consistent academic structure with six course categories.

### Injected Violations

| Rule | Violation | Modified Documents |
|---|---|---:|
| R01 | Incorrect weighted-score data type | 20 |
| R02 | Missing club field | 20 |
| R03 | Score outside permitted range | 20 |
| R04 | Incorrect weighted average | 20 |
| R05 | Duplicate student identifier | 20 |
| Total | | 100 |

## 5. Heterogeneous Synthetic Dataset

Directory: [heterogeneous](heterogeneous/)

| File | Contents |
|---|---|
| clean_heterogeneous_1000.json | 1000 clean documents |
| corrupted_heterogeneous_1000.json | 1000 documents including 100 modified records |
| ground_truth_heterogeneous_1000.json | Injected violation records |
| profile_manifest_1000.json | Approved profile assignments |

### Schema Profiles

| Profile | Documents | Course Categories | Club Policy | Applicable Rules |
|---|---:|---:|---|---:|
| P01 | 400 | 6 | Required | 9 |
| P02 | 300 | 6 | Prohibited | 7 |
| P03 | 300 | 3 | Required | 9 |

### Injected Violations

| Rule | Violation | Modified Documents |
|---|---|---:|
| R01 | Incorrect weighted-score data type | 10 |
| R02 | Missing required club field | 10 |
| R03 | Score outside permitted range | 10 |
| R04 | Incorrect weighted average | 10 |
| R05 | Duplicate student identifier | 10 |
| R06 | Invalid course credit | 10 |
| R07 | Inconsistent course array lengths | 10 |
| R09 | Incorrect student identifier type | 10 |
| SP02 | Prohibited club field | 10 |
| SP04 | Missing required course category | 10 |
| Total | | 100 |

The heterogeneous dataset is derived from the homogeneous dataset using a controlled random seed of 42.

## 6. Ground Truth

Ground truth records contain:

- Record index.
- Original student identifier.
- Rule identifier.
- Affected field path.
- Original value.
- Injected value.
- Profile identifier where applicable.

Duplicate identifiers may implicate both the modified document and an existing document. Injection counts refer to intentionally modified documents.

## 7. Dataset Preparation

| Script | Purpose |
|---|---|
| generate_test.py | Preliminary controlled modifications |
| generate_heterogeneous.py | Heterogeneous dataset generation |

The homogeneous datasets are retained as fixed experimental inputs.

The exact standalone homogeneous generator has not been confirmed in the tracked repository.

## 8. Limitations

The datasets represent controlled academic scenarios rather than every possible JSON application domain.

Clean documents used for schema extraction overlap with the evaluation dataset.

Independent schema calibration and database population scalability are outside the completed experimental scope.

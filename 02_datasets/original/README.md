# Original Academic Dataset

## Source

The reference dataset originates from the academic
case provided in the JsonCurer repository.

Original repository:
https://github.com/changevis/JsonCurer

Original paper:
https://dwe.ng/pdf/jsoncurer.pdf

DOI:
https://doi.org/10.1109/TVCG.2024.3388556

## Dataset Characteristics

- Application scenario: Academic student records.
- Number of documents: 52.
- Format: Nested JSON.
- Document structures: Academic and course information.

## Main Attributes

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

The original records contain naturally occurring
structural variations and incomplete values.

Missing or null values are not automatically treated
as violations without an applicable integrity policy.

## Research Usage

The original dataset is used to:

1. Understand the academic document structure.
2. Investigate aggregated schema extraction.
3. Examine baseline data quality detection.
4. Inform controlled synthetic dataset design.

## Availability

The original dataset is not separately redistributed
in this directory.

It can be obtained from the original JsonCurer
repository, subject to applicable data usage terms.

The original implementation is retained under
01_baseline/JsonCurer as a Git submodule.

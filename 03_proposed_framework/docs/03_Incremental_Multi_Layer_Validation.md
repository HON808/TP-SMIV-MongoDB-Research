# Incremental Multi-Layer Integrity Validation (IMV)

## 1. Motivation

Repeated full validation can introduce redundant
rule execution when only a limited portion of a
nested JSON document has changed.

## 2. Objective

Execute affected integrity rules while maintaining
equivalent validation results under defined conditions.

## 3. Validation Conditions

Incremental validation requires:

- A trusted previously validated document.
- A compatible approved schema profile.
- An unchanged applicable integrity policy.
- Complete rule dependency definitions.

When these conditions cannot be established,
full applicable validation is performed.

## 4. Validation Procedure

    INPUT: Previous document OLD
    INPUT: Updated document NEW
    INPUT: Applicable rule plan A

    IF previous state is not trusted:
        RETURN full validation of NEW

    IF profile or integrity policy has changed:
        RETURN full validation of NEW

    Detect changed field paths C

    IF root replacement requires full validation:
        RETURN full validation of NEW

    Retrieve affected rules using dependency index

    Add mandatory applicable rules

    Evaluate separate profile constraints

    Execute selected integrity rules

    RETURN structured validation report

## 5. Integrity Layers

- Structural integrity.
- Domain integrity.
- Semantic integrity.
- Entity integrity.

Referential integrity is not enabled in the
evaluated implementation.

## 6. Example

For profile P01, a club-only update requires:

- R02: Required club field.
- R05: Unique student identifier.
- R10: Club data type.

The other applicable rule handlers can be skipped
under the defined incremental validation conditions.

Full validation executes nine rule handlers.

Incremental validation executes three rule handlers
for this example.

## 7. Experimental Results

| Method | Handler Executions |
|---|---:|
| M4 | 9240 |
| M5 | 3247 |
| M5-OPT | 3247 |

Workload:

- 1000 valid updates.
- 100 invalid updates.
- 1100 update cases.

Rule execution reduction:

    (9240 - 3247) / 9240 * 100 = 64.86%

The evaluated incremental and full validation methods
produced equivalent results for the controlled workload.

## 8. Correctness Conditions

Equivalence is conditional on the previous state
being valid and trusted, complete dependencies,
stable applicable policies and required checks
involving external state.

The experiments provide empirical evidence for
the tested workload rather than a universal proof
for every possible JSON document.

## 9. Performance Considerations

Reduced handler execution does not guarantee
reduced overall latency.

Change detection, dependency lookup, state
verification and database operations contribute
additional processing overhead.

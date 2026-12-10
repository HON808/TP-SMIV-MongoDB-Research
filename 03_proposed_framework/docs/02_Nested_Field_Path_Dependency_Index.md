# Nested Field-Path Dependency Index (NFDI)

## 1. Motivation

A localized document update may affect only a subset
of the integrity rules applicable to that document.

Full validation can repeatedly execute unrelated rules.

## 2. Objective

Map nested document fields to dependent integrity
rules and identify affected rules after updates.

## 3. Inputs

- Approved schema profile.
- Applicable rule plan.
- Rule dependency definitions.
- Changed field paths.

## 4. Dependency Mapping

| Changed Field | Dependent Rules |
|---|---|
| scores | R03 R04 R07 |
| credits | R04 R06 R07 |
| secScore | R01 R04 |
| courseNames | R07 |
| studentId | R05 R09 |
| club | R02 R10 |

The table uses simplified logical field names.

The implementation uses normalized nested field paths.

## 5. Path Matching

A dependency is affected when the changed path and
the dependency path overlap.

This includes:

- Exact path matches.
- Ancestor path matches.
- Descendant path matches.

Replacing a parent object can affect rules associated
with its nested child fields.

Array changes are conservatively associated with
their relevant array path.

## 6. Algorithm

    INPUT: Changed paths C
    INPUT: Dependency index D
    INPUT: Applicable rules A

    Initialize affected rule set Q

    FOR each changed path c in C:
        Retrieve overlapping dependencies from D
        Add associated applicable rules to Q

    Add mandatory applicable rules to Q

    RETURN Q in deterministic rule order

## 7. Mandatory Rule

R05 student identifier uniqueness remains mandatory
in the evaluated incremental implementation.

Uniqueness depends on external database state and
cannot be determined solely from local field changes.

## 8. Implementation

- dependency_index.py
- optimized_dependency_index.py
- change_detector.py
- optimized_change_detector.py

## 9. Optimization

The original index evaluates normalized dependency
path overlap.

The optimized implementation uses precomputed
exact-path and prefix-related mappings to reduce
repeated dependency lookup work.

## 10. Limitations

Dependency definitions must be complete.

Incorrect or incomplete dependencies could cause
affected integrity rules to be omitted.

The index must remain consistent with the active
profile and integrity policy.

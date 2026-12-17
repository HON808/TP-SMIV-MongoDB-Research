# MongoDB Implementation

## Purpose

MongoDB is the NoSQL database platform used to
implement and evaluate integrity enforcement.

The database is not used merely to store
experimental outputs.

## Native Validation Mechanisms

| Mechanism | Purpose |
|---|---|
| JSON Schema | Structural and domain constraints |
| Query expressions | Semantic and related-field constraints |
| Unique indexes | Student identifier uniqueness |
| Strict validation | Apply configured validation requirements |
| Error validation action | Reject invalid database writes |

## Implementation Files

| File | Purpose |
|---|---|
| test_connection.py | Verify MongoDB connectivity |
| inspect_dataset.py | Inspect document structure |
| native_validator.py | Native homogeneous validation |
| setup_database.py | Configure database collections |
| test_native_rules.py | Native rule functional testing |
| run_native_experiment.py | Native validation benchmark |
| heterogeneous_native_validator.py | Profile-specific native constraints |
| setup_heterogeneous_database.py | Heterogeneous collection setup |
| test_heterogeneous_native.py | Heterogeneous functional testing |
| test_heterogeneous_native_dataset.py | Dataset correctness evaluation |

## Integrated Validation

The integration architecture is described below.

## Database Environment

- MongoDB Community Server 8.0.40.
- PyMongo 4.18.3.
- Local standalone deployment.
- Connection: mongodb://127.0.0.1:27017.

## Experimental Safety

Use dedicated research collections.

Database setup and benchmark scripts may recreate
experimental collections.

Do not execute them against production databases.


## Integrated Validation Architecture

~~~mermaid
flowchart TD
    A[Update Request] --> B[Retrieve Previous Document]
    B --> C[Verify Revision and Trusted State]
    C --> D[Full or Incremental Validation]
    D --> E{Valid?}
    E -->|No| F[Reject Request]
    E -->|Yes| G[Generate Validation Token]
    G --> H[Revision-Conditional Write]
    H --> I[MongoDB Native Constraints]
    I --> J[Database Write Result]
~~~

## Trusted Validation State

HMAC-based validation tokens verify the integrity of previously validated document states.

If the previous state cannot be trusted, the application performs full applicable validation.

The mechanism assumes controlled database writers and secure secret management. It is not a complete authorization or replay-prevention mechanism.

## Concurrency Control

Revision-based conditional writes prevent stale updates from silently overwriting newer document versions.

## Native Integrity Enforcement

MongoDB native schema constraints, query expressions and unique indexes remain active during integrated application validation.

## Integration Components

| Component | Source File |
|---|---|
| Integrated adapter | ../03_proposed_framework/integrated_mongodb_adapter.py |
| Trusted state | ../03_proposed_framework/trusted_validation_state.py |
| Native heterogeneous validation | heterogeneous_native_validator.py |
| Concurrency tests | ../03_proposed_framework/test_concurrency.py |

## Experimental Evidence

- [MongoDB Integration Tests](../../05_results/mongodb_integration/)
- [End-to-End Benchmark](../../05_results/mongodb_end_to_end/)

The evaluated implementation uses a local standalone MongoDB deployment.

Distributed database behaviour is outside the completed experimental scope.

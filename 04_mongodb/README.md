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

See [MongoDB Integration](docs/MongoDB_Integration.md)
for trusted state verification and concurrency control.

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

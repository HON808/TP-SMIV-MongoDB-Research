import time

from copy import deepcopy
from pymongo.errors import DuplicateKeyError, WriteError

from schema_profiler import get_profile

from profile_aware_full_validator import (
    ProfileAwareFullValidator
)

from compiled_schema_validator import (
    CompiledSchemaValidator
)

from incremental_validator import (
    IncrementalValidator
)

from detector_optimized_validator import (
    DetectorOptimizedValidator
)

from index_optimized_validator import (
    IndexOptimizedValidator
)

from optimized_incremental_validator import (
    OptimizedIncrementalValidator
)

from trusted_validation_state import (
    TrustedValidationState,
    extract_payload,
    METADATA_FIELDS
)


MODEL_CLASSES = {
    "M3-H": ProfileAwareFullValidator,
    "M4": CompiledSchemaValidator,
    "M5": IncrementalValidator,
    "M5-A": DetectorOptimizedValidator,
    "M5-B": IndexOptimizedValidator,
    "M5-OPT": OptimizedIncrementalValidator
}


INCREMENTAL_MODELS = {
    "M5", "M5-A", "M5-B", "M5-OPT"
}


def elapsed_ms(start):

    return (time.perf_counter() - start) * 1000


class IntegratedMongoDBAdapter:

    def __init__(
        self,
        collection,
        model,
        trusted_state
    ):

        if model not in MODEL_CLASSES:
            raise ValueError("Unknown model")

        if not collection.write_concern.acknowledged:
            raise ValueError("Acknowledged writes required")

        self.collection = collection
        self.model = model
        self.state = trusted_state
        self.validator = MODEL_CLASSES[model]()

    def _id_exists(
        self,
        student_id,
        exclude_id=None
    ):

        query = {"studentId": student_id}

        if exclude_id is not None:

            query["_id"] = {"$ne": exclude_id}

        return self.collection.find_one(
            query,
            {"_id": 1}
        ) is not None

    def _check_payload(self, payload):

        if not isinstance(payload, dict):
            raise TypeError("Expected JSON object")

        if METADATA_FIELDS.intersection(payload):
            raise ValueError("Reserved metadata supplied")

    def _validate_full(
        self,
        payload,
        callback,
        profile_id
    ):

        if self.model in INCREMENTAL_MODELS:

            return self.validator.validate_insert(
                payload,
                callback,
                profile_id
            )

        result = self.validator.validate(
            payload,
            callback,
            profile_id
        )

        if isinstance(result, dict):
            return result["report"]

        return result

    def _new_result(self, operation):

        return {
            "model": self.model,
            "operation": operation,
            "accepted": False,
            "status": None,
            "mode": None,
            "trusted_state": None,
            "trust_reason": None,
            "fallback_reason": None,
            "executed_rules": [],
            "rules_executed": 0,
            "changed_paths": [],
            "violations": [],
            "database_error_code": None,
            "revision": None,
            "timing_ms": {
                "read": 0.0,
                "trust_verification": 0.0,
                "validation": 0.0,
                "token_issuance": 0.0,
                "database_write": 0.0,
                "end_to_end": 0.0
            }
        }

    def _attach_report(self, result, report):

        result["executed_rules"] = list(
            report.executed_rules
        )

        result["rules_executed"] = len(
            report.executed_rules
        )

        result["violations"] = [
            violation.to_dict()
            for violation in report.violations
        ]

    def _finish(self, result, start):

        result["timing_ms"]["end_to_end"] = (
            elapsed_ms(start)
        )

        return result

    def _write(
        self,
        document,
        result,
        expected_revision=None
    ):

        start = time.perf_counter()

        try:

            if expected_revision is None:

                self.collection.insert_one(document)

            else:

                outcome = self.collection.replace_one(
                    {
                        "_id": document["_id"],
                        "_revision": expected_revision
                    },
                    document,
                    upsert=False
                )

                if outcome.matched_count != 1:

                    result["status"] = (
                        "REVISION_CONFLICT"
                    )

                    return

            result["accepted"] = True
            result["status"] = "ACCEPTED"
            result["revision"] = document["_revision"]

        except DuplicateKeyError as exc:

            result["status"] = "DATABASE_DUPLICATE"

            result["database_error_code"] = exc.code

        except WriteError as exc:

            if exc.code != 121:
                raise

            result["status"] = "DATABASE_VALIDATION"

            result["database_error_code"] = exc.code

        finally:

            result["timing_ms"]["database_write"] = (
                elapsed_ms(start)
            )

    def insert_document(
        self,
        payload,
        document_id,
        profile_id="P01"
    ):

        start = time.perf_counter()

        self._check_payload(payload)

        payload = deepcopy(payload)

        profile = get_profile(profile_id)

        result = self._new_result("insert")

        result["mode"] = "full_insert"

        stage = time.perf_counter()

        report = self._validate_full(
            payload,
            self._id_exists,
            profile_id
        )

        result["timing_ms"]["validation"] = (
            elapsed_ms(stage)
        )

        self._attach_report(result, report)

        if not report.valid:

            result["status"] = "APPLICATION_REJECTED"

            return self._finish(result, start)

        stage = time.perf_counter()

        document = self.state.issue(
            payload=payload,
            document_id=document_id,
            profile_id=profile_id,
            profile_version=profile.version,
            revision=1
        )

        result["timing_ms"]["token_issuance"] = (
            elapsed_ms(stage)
        )

        self._write(document, result)

        return self._finish(result, start)

    def update_document(
        self,
        document_id,
        new_payload,
        expected_revision,
        profile_id=None
    ):

        start = time.perf_counter()

        self._check_payload(new_payload)

        new_payload = deepcopy(new_payload)

        if type(expected_revision) is not int:
            raise ValueError("Invalid expected revision")

        if expected_revision < 1:
            raise ValueError("Invalid expected revision")

        result = self._new_result("update")

        stage = time.perf_counter()

        old = self.collection.find_one({
            "_id": document_id
        })

        result["timing_ms"]["read"] = (
            elapsed_ms(stage)
        )

        if old is None:

            result["status"] = "NOT_FOUND"

            return self._finish(result, start)

        old_revision = old.get("_revision")

        if (
            type(old_revision) is not int
            or old_revision != expected_revision
        ):

            result["status"] = "REVISION_CONFLICT"

            return self._finish(result, start)

        old_profile_id = old.get("_profile_id")

        target_profile_id = (
            profile_id
            if profile_id is not None
            else old_profile_id
        )

        profile = get_profile(target_profile_id)

        stage = time.perf_counter()

        trusted, reason = self.state.verify(
            old,
            target_profile_id,
            profile.version
        )

        result["timing_ms"]["trust_verification"] = (
            elapsed_ms(stage)
        )

        result["trusted_state"] = trusted
        result["trust_reason"] = reason

        def callback(student_id):

            return self._id_exists(
                student_id,
                exclude_id=document_id
            )

        stage = time.perf_counter()

        if self.model in INCREMENTAL_MODELS:

            outcome = self.validator.validate_update(
                old_document=extract_payload(old),
                new_document=new_payload,
                id_exists=callback,
                profile_id=target_profile_id,
                old_profile_id=old_profile_id,
                old_validated=trusted,
                policy_unchanged=(
                    old.get("_validation_policy")
                    == self.state.policy_version
                )
            )

            report = outcome["report"]

            result["mode"] = outcome["mode"]

            result["fallback_reason"] = (
                outcome["fallback_reason"]
            )

            result["changed_paths"] = (
                outcome["changed_paths"]
            )

        else:

            report = self._validate_full(
                new_payload,
                callback,
                target_profile_id
            )

            result["mode"] = "full_update"

        result["timing_ms"]["validation"] = (
            elapsed_ms(stage)
        )

        self._attach_report(result, report)

        if not report.valid:

            result["status"] = "APPLICATION_REJECTED"

            return self._finish(result, start)

        stage = time.perf_counter()

        document = self.state.issue(
            payload=new_payload,
            document_id=document_id,
            profile_id=target_profile_id,
            profile_version=profile.version,
            revision=expected_revision + 1
        )

        result["timing_ms"]["token_issuance"] = (
            elapsed_ms(stage)
        )

        self._write(
            document,
            result,
            expected_revision=expected_revision
        )

        return self._finish(result, start)

import time

from compiled_schema_validator import CompiledSchemaValidator
from optimized_dependency_index import NestedFieldPathDependencyIndex
from optimized_change_detector import detect_changed_paths
from schema_profiler import get_profile
from profile_constraints import check_profile_constraints
from validation_rules import RULE_HANDLERS
from error_report import ValidationReport


class OptimizedIncrementalValidator:

    ALWAYS_EXECUTE = {"R05"}

    def __init__(self):

        start = time.perf_counter()

        self.full_validator = CompiledSchemaValidator()

        self.loader = self.full_validator.loader

        self.rules = self.full_validator.rules

        self.dependency_index = (
            NestedFieldPathDependencyIndex(self.loader)
        )

        self.initialization_ms = (
            time.perf_counter() - start
        ) * 1000

    def validate_insert(
        self,
        document,
        id_exists,
        profile_id="P01"
    ):

        return self.full_validator.validate(
            document,
            id_exists,
            profile_id
        )

    def validate_update(
        self,
        old_document,
        new_document,
        id_exists,
        profile_id="P01",
        old_profile_id=None,
        old_validated=False,
        policy_unchanged=False
    ):

        if not isinstance(new_document, dict):
            raise TypeError("Expected a JSON object")

        if not callable(id_exists):
            raise TypeError("Expected uniqueness callback")

        start = time.perf_counter()

        profile = get_profile(profile_id)

        plan = self.loader.get_plan(profile_id)

        applicable = list(plan["applicable_rules"])

        fallback_reason = None

        if not isinstance(old_document, dict):

            fallback_reason = "Missing trusted old document"

        elif not old_validated:

            fallback_reason = "Old document validity unknown"

        elif old_profile_id != profile_id:

            fallback_reason = "Profile changed or unknown"

        elif not policy_unchanged:

            fallback_reason = "Policy changed or unknown"

        changed_paths = set()

        if fallback_reason is None:

            changed_paths = detect_changed_paths(
                old_document,
                new_document
            )

            if "$ROOT" in changed_paths:

                fallback_reason = "Root replacement"

        if fallback_reason is not None:

            selected = applicable

            affected = applicable

            mode = "full_fallback"

        else:

            affected = (
                self.dependency_index.affected_rules(
                    profile_id,
                    changed_paths
                )
            )

            selected_set = (
                set(affected) | self.ALWAYS_EXECUTE
            )

            selected = [
                rule_id
                for rule_id in applicable
                if rule_id in selected_set
            ]

            mode = "incremental"

        context = {
            "id_exists": id_exists,
            "profile": profile
        }

        violations = check_profile_constraints(
            new_document,
            profile
        )

        executed = []

        for rule_id in selected:

            rule = self.rules[rule_id]

            handler = RULE_HANDLERS[rule_id]

            violations.extend(
                handler(new_document, rule, context)
            )

            executed.append(rule_id)

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        report = ValidationReport(
            student_id=new_document.get("studentId"),
            executed_rules=executed,
            violations=violations,
            validation_time_ms=elapsed
        )

        skipped = [
            rule_id
            for rule_id in applicable
            if rule_id not in executed
        ]

        reduction = (
            1 - len(executed) / len(applicable)
        ) * 100

        return {
            "report": report,
            "mode": mode,
            "fallback_reason": fallback_reason,
            "changed_paths": sorted(changed_paths),
            "affected_rules": affected,
            "mandatory_rules": [
                r for r in applicable
                if r in self.ALWAYS_EXECUTE
            ],
            "executed_rules": executed,
            "skipped_rules": skipped,
            "full_rule_count": len(applicable),
            "executed_rule_count": len(executed),
            "rule_reduction_percent": reduction
        }


if __name__ == "__main__":

    validator = OptimizedIncrementalValidator()

    print("Incremental validator initialized")

    print(
        "Initialization time (ms):",
        validator.initialization_ms
    )


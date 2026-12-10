import time

from rule_registry import get_active_rules
from validation_rules import RULE_HANDLERS
from error_report import ValidationReport
from schema_profiler import get_profile
from profile_constraints import check_profile_constraints


class ProfileAwareFullValidator:

    def __init__(self):

        self.rules = tuple(get_active_rules())

    def validate(
        self,
        document,
        id_exists,
        profile_id="P01"
    ):

        if not isinstance(document, dict):
            raise TypeError("Expected a JSON object")

        if not callable(id_exists):
            raise TypeError("Expected uniqueness callback")

        start = time.perf_counter()

        profile = get_profile(profile_id)

        context = {
            "id_exists": id_exists,
            "profile": profile
        }

        violations = check_profile_constraints(
            document, profile
        )

        executed_rules = []

        dispatched_rules = []

        skipped_rules = []

        for rule in self.rules:

            rule_id = rule.rule_id

            dispatched_rules.append(rule_id)

            if rule_id not in profile.applicable_rules:

                skipped_rules.append(rule_id)
                continue

            handler = RULE_HANDLERS[rule_id]

            violations.extend(
                handler(document, rule, context)
            )

            executed_rules.append(rule_id)

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        report = ValidationReport(
            student_id=document.get("studentId"),
            executed_rules=executed_rules,
            violations=violations,
            validation_time_ms=elapsed
        )

        return {
            "report": report,
            "dispatched_rules": dispatched_rules,
            "skipped_rules": skipped_rules
        }

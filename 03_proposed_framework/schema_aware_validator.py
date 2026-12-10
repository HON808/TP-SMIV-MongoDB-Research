import time

from rule_registry import get_active_rules
from validation_rules import RULE_HANDLERS
from error_report import ValidationReport
from schema_profiler import get_profile


class SchemaAwareValidator:

    def __init__(self):

        self.rules = {
            rule.rule_id: rule
            for rule in get_active_rules()
        }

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

        violations = []
        executed_rules = []

        context = {
            "id_exists": id_exists,
            "profile": profile
        }

        for rule_id in profile.applicable_rules:

            rule = self.rules[rule_id]

            handler = RULE_HANDLERS[rule_id]

            violations.extend(
                handler(document, rule, context)
            )

            executed_rules.append(rule_id)

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        return ValidationReport(
            student_id=document.get("studentId"),
            executed_rules=executed_rules,
            violations=violations,
            validation_time_ms=elapsed
        )

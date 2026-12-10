import time

from rule_registry import get_active_rules
from validation_rules import RULE_HANDLERS
from error_report import ValidationReport
from schema_profiler import get_profile
from profile_constraints import check_profile_constraints
from compiled_plan_loader import CompiledPlanLoader


class CompiledSchemaValidator:

    def __init__(self):

        start = time.perf_counter()

        self.loader = CompiledPlanLoader()

        self.rules = {
            rule.rule_id: rule
            for rule in get_active_rules()
        }

        self.initialization_ms = (
            time.perf_counter() - start
        ) * 1000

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

        plan = self.loader.get_plan(profile_id)

        context = {
            "id_exists": id_exists,
            "profile": profile
        }

        violations = check_profile_constraints(
            document, profile
        )

        executed_rules = []

        for mapping in plan["rule_mappings"]:

            rule_id = mapping["rule_id"]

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


if __name__ == "__main__":

    validator = CompiledSchemaValidator()

    print("Compiled schema validator initialized")
    print(
        "Initialization time (ms):",
        validator.initialization_ms
    )

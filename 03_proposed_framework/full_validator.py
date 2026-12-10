import time

from rule_registry import get_active_rules
from validation_rules import RULE_HANDLERS
from error_report import ValidationReport


class FullValidator:

    def __init__(self):

        self.rules = get_active_rules()

        for rule in self.rules:

            if rule.rule_id not in RULE_HANDLERS:

                raise ValueError(
                    f"Missing handler: {rule.rule_id}"
                )


    def validate(self, document, id_exists):

        if not isinstance(document, dict):

            raise TypeError(
                "Input document must be a dictionary"
            )

        if not callable(id_exists):

            raise TypeError(
                "A uniqueness checking function is required"
            )

        start = time.perf_counter()

        violations = []
        executed_rules = []

        context = {
            "id_exists": id_exists
        }

        for rule in self.rules:

            handler = RULE_HANDLERS[rule.rule_id]

            rule_violations = handler(
                document,
                rule,
                context
            )

            executed_rules.append(rule.rule_id)

            violations.extend(rule_violations)

        elapsed = (
            time.perf_counter() - start
        ) * 1000

        return ValidationReport(
            student_id=document.get("studentId"),
            executed_rules=executed_rules,
            violations=violations,
            validation_time_ms=elapsed
        )

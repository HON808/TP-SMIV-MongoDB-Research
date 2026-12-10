from dataclasses import dataclass, asdict
from typing import Any


@dataclass
class Violation:

    rule_id: str
    layer: str
    field_path: str
    message: str
    expected: Any
    actual: Any

    def to_dict(self):

        return asdict(self)


@dataclass
class ValidationReport:

    student_id: Any
    executed_rules: list
    violations: list
    validation_time_ms: float

    @property
    def valid(self):

        return len(self.violations) == 0

    def to_dict(self):

        return {
            "student_id": self.student_id,
            "valid": self.valid,
            "rules_executed": len(self.executed_rules),
            "executed_rules": self.executed_rules,
            "violation_count": len(self.violations),
            "violations": [
                violation.to_dict()
                for violation in self.violations
            ],
            "validation_time_ms": self.validation_time_ms
        }

from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:

    rule_id: str
    name: str
    layer: str
    dependencies: tuple
    enabled: bool = True


RULES = (

    Rule(
        "R01",
        "Numeric section score",
        "Structural",
        ("courses.*.secScore",)
    ),

    Rule(
        "R02",
        "Required club field",
        "Structural",
        ("club",)
    ),

    Rule(
        "R03",
        "Valid score range",
        "Domain",
        ("courses.*.scores",)
    ),

    Rule(
        "R04",
        "Correct weighted average",
        "Semantic",
        (
            "courses.*.scores",
            "courses.*.credits",
            "courses.*.secScore"
        )
    ),

    Rule(
        "R05",
        "Unique student ID",
        "Entity",
        ("studentId",)
    ),

    Rule(
        "R06",
        "Positive credits",
        "Domain",
        ("courses.*.credits",)
    ),

    Rule(
        "R07",
        "Equal array lengths",
        "Semantic",
        (
            "courses.*.scores",
            "courses.*.credits",
            "courses.*.courseNames"
        )
    ),

    Rule(
        "R08",
        "Valid course reference",
        "Referential",
        ("courses.*.courseNames",),
        enabled=False
    ),

    Rule(
        "R09",
        "Student ID type",
        "Structural",
        ("studentId",)
    ),

    Rule(
        "R10",
        "Club array type",
        "Structural",
        ("club",)
    )
)


def get_active_rules():

    return tuple(
        rule for rule in RULES
        if rule.enabled
    )


if __name__ == "__main__":

    print("TP-SMIV Rule Registry")
    print("Total registered rules:", len(RULES))
    print("Active rules:", len(get_active_rules()))

    for rule in RULES:

        print(
            rule.rule_id,
            rule.layer,
            rule.name,
            rule.dependencies,
            "ACTIVE" if rule.enabled else "DISABLED"
        )

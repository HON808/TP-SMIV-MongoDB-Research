from dataclasses import dataclass

from validation_rules import COURSE_CATEGORIES
from rule_registry import get_active_rules


@dataclass(frozen=True)
class SchemaProfile:

    profile_id: str
    name: str
    version: int
    required_fields: tuple
    course_categories: tuple
    applicable_rules: tuple


ALL_RULES = tuple(
    rule.rule_id
    for rule in get_active_rules()
)

COMMON_FIELDS = (
    "studentId",
    "courses"
)

PROFILES = {

    "P01": SchemaProfile(
        profile_id="P01",
        name="Standard Academic Record",
        version=1,
        required_fields=COMMON_FIELDS + ("club",),
        course_categories=COURSE_CATEGORIES,
        applicable_rules=ALL_RULES
    ),

    "P02": SchemaProfile(
        profile_id="P02",
        name="Academic-Only Record",
        version=1,
        required_fields=COMMON_FIELDS,
        course_categories=COURSE_CATEGORIES,
        applicable_rules=tuple(
            rule_id
            for rule_id in ALL_RULES
            if rule_id not in ("R02", "R10")
        )
    ),

    "P03": SchemaProfile(
        profile_id="P03",
        name="Partial Academic Record",
        version=1,
        required_fields=COMMON_FIELDS + ("club",),
        course_categories=COURSE_CATEGORIES[:3],
        applicable_rules=ALL_RULES
    )
}


def get_profile(profile_id):

    if profile_id not in PROFILES:

        raise ValueError(
            f"Unknown schema profile: {profile_id}"
        )

    return PROFILES[profile_id]


if __name__ == "__main__":

    for profile in PROFILES.values():

        print("\nProfile ID:", profile.profile_id)
        print("Name:", profile.name)
        print("Version:", profile.version)
        print("Required fields:", profile.required_fields)
        print("Course categories:", len(profile.course_categories))
        print("Applicable rules:", profile.applicable_rules)
        print("Total applicable rules:", len(profile.applicable_rules))

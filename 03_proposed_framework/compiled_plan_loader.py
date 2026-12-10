import json
import hashlib

from pathlib import Path

from schema_profiler import get_profile
from schema_rule_mapper import (
    expand_schema,
    expected_fields,
    rule_paths
)

ROOT = Path(__file__).resolve().parents[1]

PLAN_DIR = (
    ROOT / "03_proposed_framework" /
    "schema_profiles" / "compiled"
)

SCHEMA_DIR = (
    ROOT / "06_results" /
    "schema_aware" /
    "jsoncurer_schema_inspection"
)


class CompiledPlanLoader:

    def __init__(self):

        self.plans = {}

        for profile_id in ["P01", "P02", "P03"]:

            self.plans[profile_id] = (
                self.load_plan(profile_id)
            )

    def load_plan(self, profile_id):

        profile = get_profile(profile_id)

        filename = (
            PLAN_DIR /
            (profile_id + "_rule_plan.json")
        )

        with open(filename, encoding="utf-8-sig") as f:

            plan = json.load(f)

        def require(condition, message):

            if not condition:

                raise ValueError(
                    profile_id + ": " + message
                )

        require(
            plan["profile_id"] == profile_id,
            "Profile ID mismatch"
        )

        require(
            plan["profile_version"] == profile.version,
            "Profile version mismatch"
        )

        require(
            plan["schema_compatible"] is True,
            "Schema is not compatible"
        )

        require(
            plan["schema_source"] == "JsonCurer",
            "Unexpected schema source"
        )

        schema_file = (
            SCHEMA_DIR /
            (profile_id + "_aggregated_schema.json")
        )

        raw = schema_file.read_bytes()

        actual_hash = hashlib.sha256(raw).hexdigest()

        require(
            actual_hash == plan["schema_sha256"],
            "Schema fingerprint mismatch"
        )

        observed = expand_schema(
            json.loads(raw.decode("utf-8-sig"))
        )

        require(
            observed == plan["observed_fields"],
            "Observed field mapping mismatch"
        )

        require(
            tuple(plan["approved_course_categories"])
            == profile.course_categories,
            "Course category mismatch"
        )

        require(
            tuple(plan["applicable_rules"])
            == profile.applicable_rules,
            "Applicable rule mismatch"
        )

        for path, datatype in expected_fields(profile).items():

            require(
                observed.get(path) == datatype,
                "Required field mismatch: " + path
            )

        observed_categories = {
            path[len("courses."):]
            for path, datatype in observed.items()
            if path.startswith("courses.")
            and datatype == "object"
        }

        require(
            observed_categories == set(profile.course_categories),
            "Observed course categories mismatch"
        )

        require(
            profile_id != "P02" or "club" not in observed,
            "Forbidden club field"
        )

        mappings = plan["rule_mappings"]

        require(
            [m["rule_id"] for m in mappings]
            == list(profile.applicable_rules),
            "Rule mapping mismatch"
        )

        for mapping in mappings:

            rule_id = mapping["rule_id"]

            require(
                mapping["field_paths"]
                == rule_paths(rule_id, profile),
                "Dependency mapping mismatch: " + rule_id
            )

            for path in mapping["field_paths"]:

                require(
                    path in observed,
                    "Unresolved path: " + path
                )

        return plan

    def get_plan(self, profile_id):

        if profile_id not in self.plans:

            raise ValueError(
                "Unknown profile: " + profile_id
            )

        return self.plans[profile_id]


if __name__ == "__main__":

    loader = CompiledPlanLoader()

    for profile_id in ["P01", "P02", "P03"]:

        plan = loader.get_plan(profile_id)

        print("\nProfile:", profile_id)
        print("Schema source:", plan["schema_source"])
        print("Version:", plan["profile_version"])
        print("Mapped rules:", len(plan["rule_mappings"]))
        print("Fingerprint verified: True")
        print("Status: LOADED")

    print("\nAll compiled rule plans loaded")

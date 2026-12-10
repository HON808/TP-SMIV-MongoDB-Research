import json
import hashlib

from pathlib import Path

from schema_profiler import get_profile
from rule_registry import get_active_rules

ROOT = Path(__file__).resolve().parents[1]

SOURCE = (
    ROOT / "06_results" /
    "schema_aware" /
    "jsoncurer_schema_inspection"
)

OUTPUT = (
    ROOT / "03_proposed_framework" /
    "schema_profiles" / "compiled"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

TYPE_MAP = {
    "s": "string",
    "n": "number"
}


def expand_schema(node, path=""):

    fields = {}

    if isinstance(node, dict):

        if path:
            fields[path] = "object"

        for key, value in node.items():

            for original_key in key.split("#;"):

                next_path = (
                    path + "." + original_key
                    if path
                    else original_key
                )

                nested = expand_schema(
                    value, next_path
                )

                for field, datatype in nested.items():

                    if (
                        field in fields
                        and fields[field] != datatype
                    ):
                        raise ValueError(
                            "Conflicting schema: " + field
                        )

                    fields[field] = datatype

    elif isinstance(node, list):

        if path:

            fields[path] = "array"

            for item in node:

                nested = expand_schema(
                    item, path + "[]"
                )

                for field, datatype in nested.items():

                    if (
                        field in fields
                        and fields[field] != datatype
                    ):
                        raise ValueError(
                            "Conflicting array schema: " + field
                        )

                    fields[field] = datatype

        else:

            if len(node) != 1:

                raise ValueError(
                    "Expected one root schema variant"
                )

            fields.update(
                expand_schema(node[0], path)
            )

    elif isinstance(node, str):

        if node not in TYPE_MAP:

            raise ValueError(
                "Unsupported schema type: " + node
            )

        fields[path] = TYPE_MAP[node]

    else:

        raise ValueError(
            "Unsupported schema representation"
        )

    return fields


def expected_fields(profile):

    expected = {
        "studentId": "string",
        "courses": "object"
    }

    if "club" in profile.required_fields:

        expected["club"] = "array"
        expected["club[]"] = "string"

    for category in profile.course_categories:

        prefix = "courses." + category

        expected.update({
            prefix: "object",
            prefix + ".scores": "array",
            prefix + ".scores[]": "number",
            prefix + ".credits": "array",
            prefix + ".credits[]": "number",
            prefix + ".courseNames": "array",
            prefix + ".courseNames[]": "string",
            prefix + ".secScore": "number"
        })

    return expected


def rule_paths(rule_id, profile):

    paths = {
        "R01": ["secScore"],
        "R03": ["scores[]"],
        "R04": ["scores[]", "credits[]", "secScore"],
        "R06": ["credits[]"],
        "R07": ["scores", "credits", "courseNames"]
    }

    if rule_id in ("R05", "R09"):
        return ["studentId"]

    if rule_id == "R02":
        return ["club"]

    if rule_id == "R10":
        return ["club", "club[]"]

    if rule_id not in paths:
        raise ValueError("Unsupported rule: " + rule_id)

    return [
        "courses." + category + "." + field
        for category in profile.course_categories
        for field in paths[rule_id]
    ]


def compile_profile(profile_id):

    profile = get_profile(profile_id)

    filename = (
        SOURCE /
        (profile_id + "_aggregated_schema.json")
    )

    raw = filename.read_bytes()

    schema = json.loads(
        raw.decode("utf-8-sig")
    )

    observed = expand_schema(schema)

    expected = expected_fields(profile)

    missing = sorted(
        set(expected) - set(observed)
    )

    type_mismatches = [
        {
            "path": path,
            "expected": datatype,
            "observed": observed[path]
        }
        for path, datatype in expected.items()
        if path in observed
        and observed[path] != datatype
    ]

    observed_categories = {
        path[len("courses."):]
        for path, datatype in observed.items()
        if path.startswith("courses.")
        and datatype == "object"
    }

    extra_categories = sorted(
        observed_categories -
        set(profile.course_categories)
    )

    forbidden_club = (
        profile_id == "P02"
        and "club" in observed
    )

    compatible = not (
        missing
        or type_mismatches
        or extra_categories
        or forbidden_club
    )

    if not compatible:

        raise ValueError(
            json.dumps({
                "profile_id": profile_id,
                "missing": missing,
                "type_mismatches": type_mismatches,
                "extra_categories": extra_categories,
                "forbidden_club": forbidden_club
            }, indent=2)
        )

    registry = {
        rule.rule_id: rule
        for rule in get_active_rules()
    }

    mappings = []

    for rule_id in profile.applicable_rules:

        fields = rule_paths(rule_id, profile)

        for path in fields:

            if path not in observed:

                raise ValueError(
                    "Unresolved rule path: " + path
                )

        mappings.append({
            "rule_id": rule_id,
            "layer": registry[rule_id].layer,
            "field_paths": fields
        })

    plan = {
        "profile_id": profile_id,
        "profile_version": profile.version,
        "schema_source": "JsonCurer",
        "schema_sha256": hashlib.sha256(raw).hexdigest(),
        "schema_compatible": compatible,
        "observed_fields": observed,
        "approved_course_categories": list(
            profile.course_categories
        ),
        "applicable_rules": list(
            profile.applicable_rules
        ),
        "rule_mappings": mappings
    }

    output_file = (
        OUTPUT /
        (profile_id + "_rule_plan.json")
    )

    with open(
        output_file, "w", encoding="utf-8"
    ) as f:

        json.dump(
            plan, f,
            indent=2,
            ensure_ascii=False
        )

    print("\nProfile:", profile_id)
    print("Schema compatible:", compatible)
    print("Normalized field paths:", len(observed))
    print("Course categories:", len(observed_categories))
    print("Mapped rules:", len(mappings))
    print("Unresolved paths:", len(missing))
    print("Type mismatches:", len(type_mismatches))
    print("Rule plan saved:", output_file)

    return plan


if __name__ == "__main__":

    for profile_id in ["P01", "P02", "P03"]:

        compile_profile(profile_id)

    print("\nAll schema rule plans compiled")

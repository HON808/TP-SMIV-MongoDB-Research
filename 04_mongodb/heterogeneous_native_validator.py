import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0, str(ROOT / "03_proposed_framework")
)

from schema_profiler import PROFILES, get_profile
from native_validator import (
    build_course_schema,
    build_semantic_rule
)

POLICY_VERSION = "TP-SMIV-v1"


def build_profile_schema(profile_id):

    profile = get_profile(profile_id)

    properties = {
        "_profile_id": {
            "bsonType": "string",
            "enum": [profile_id]
        },
        "_profile_version": {
            "bsonType": ["int", "long"],
            "enum": [profile.version]
        },
        "_revision": {
            "bsonType": ["int", "long"],
            "minimum": 1
        },
        "_validation_policy": {
            "bsonType": "string",
            "enum": [POLICY_VERSION]
        },
        "studentId": {
            "bsonType": "string"
        },
        "courses": {
            "bsonType": "object",
            "required": list(
                profile.course_categories
            ),
            "additionalProperties": False,
            "properties": {
                category: build_course_schema()
                for category in profile.course_categories
            }
        }
    }

    required = list(profile.required_fields) + [
        "_profile_id",
        "_profile_version",
        "_revision",
        "_validation_policy"
    ]

    if profile_id != "P02":

        properties["club"] = {
            "bsonType": "array",
            "items": {
                "bsonType": "string"
            }
        }

    return {
        "bsonType": "object",
        "required": required,
        "properties": properties
    }


def build_profile_validator(profile_id):

    profile = get_profile(profile_id)

    semantic_rules = [
        build_semantic_rule(category)
        for category in profile.course_categories
    ]

    conditions = [
        {
            "$jsonSchema":
                build_profile_schema(profile_id)
        },
        {
            "$expr": {
                "$cond": [
                    {
                        "$eq": [
                            "$_profile_id",
                            profile_id
                        ]
                    },
                    {"$and": semantic_rules},
                    False
                ]
            }
        }
    ]

    if profile_id == "P02":

        conditions.append({
            "club": {"$exists": False}
        })

    return {"$and": conditions}


def build_heterogeneous_validator():

    return {
        "$or": [
            build_profile_validator(profile_id)
            for profile_id in PROFILES
        ]
    }


if __name__ == "__main__":

    import json

    validator = build_heterogeneous_validator()

    print(
        json.dumps(
            validator,
            indent=2,
            ensure_ascii=False
        )
    )

    print("\nHeterogeneous validator generated")
    print("Supported profiles:", list(PROFILES))
    print("Policy:", POLICY_VERSION)

import json
import secrets

from pathlib import Path
from copy import deepcopy

from bson import BSON

from trusted_validation_state import (
    TrustedValidationState,
    extract_payload
)


ROOT = Path(__file__).resolve().parents[1]

OUTPUT = (
    ROOT / "05_results" / "reproduction_20261218"
    / "mongodb_integration"
    / "trusted_state_functional.json"
)

OUTPUT.parent.mkdir(
    parents=True,
    exist_ok=True
)


state = TrustedValidationState(
    secrets.token_bytes(32),
    "TP-SMIV-v1"
)

payload = {
    "studentId": "SYN0000001",
    "club": ["photography"],
    "birth_year": 2003,
    "courses": {
        "Example": {
            "scores": [80, 90],
            "credits": [2, 3],
            "courseNames": ["Course A", "Course B"],
            "secScore": 86.0
        }
    }
}


original = state.issue(
    payload=payload,
    document_id=1,
    profile_id="P01",
    profile_version=1,
    revision=1
)


results = []


def record(name, passed, actual):

    results.append({
        "test": name,
        "passed": bool(passed),
        "actual": actual
    })

    print(
        "PASS" if passed else "FAIL",
        "|", name,
        "|", actual
    )


def check(
    name,
    document,
    expected,
    reason=None,
    verifier=None,
    profile_id="P01",
    profile_version=1
):

    verifier = verifier or state

    trusted, actual_reason = verifier.verify(
        document,
        profile_id,
        profile_version
    )

    passed = (
        trusted == expected
        and actual_reason == reason
    )

    record(
        name,
        passed,
        {
            "trusted": trusted,
            "reason": actual_reason
        }
    )


def modified(key, value):

    document = deepcopy(original)
    document[key] = value

    return document


check(
    "T01 Valid issued document",
    original,
    True
)

check(
    "T02 Modified student ID",
    modified("studentId", "ALTERED"),
    False,
    "token_mismatch"
)

check(
    "T03 Modified club",
    modified("club", ["music"]),
    False,
    "token_mismatch"
)

document = deepcopy(original)

document["courses"]["Example"]["scores"][0] = 95

check(
    "T04 Nested score modification",
    document,
    False,
    "token_mismatch"
)

check(
    "T05 Modified revision",
    modified("_revision", 2),
    False,
    "token_mismatch"
)

check(
    "T06 Modified document identity",
    modified("_id", 2),
    False,
    "token_mismatch"
)

check(
    "T07 Modified profile",
    modified("_profile_id", "P02"),
    False,
    "profile_changed"
)

check(
    "T08 Modified profile version",
    modified("_profile_version", 2),
    False,
    "profile_version_changed"
)

check(
    "T09 Modified policy",
    modified("_validation_policy", "TP-SMIV-v2"),
    False,
    "policy_changed"
)

document = deepcopy(original)

document.pop("_validation_token")

check(
    "T10 Missing token",
    document,
    False,
    "missing_metadata"
)

check(
    "T11 Forged token",
    modified("_validation_token", "0" * 64),
    False,
    "token_mismatch"
)

check(
    "T12 Invalid token type",
    modified("_validation_token", 123),
    False,
    "invalid_token_type"
)

check(
    "T13 Invalid token length",
    modified("_validation_token", "abc"),
    False,
    "invalid_token_length"
)

check(
    "T14 Invalid revision",
    modified("_revision", 0),
    False,
    "invalid_revision"
)

check(
    "T15 Boolean revision",
    modified("_revision", True),
    False,
    "invalid_revision"
)

other_state = TrustedValidationState(
    secrets.token_bytes(32),
    "TP-SMIV-v1"
)

check(
    "T16 Different secret key",
    original,
    False,
    "token_mismatch",
    verifier=other_state
)

new_policy = TrustedValidationState(
    state.secret_key,
    "TP-SMIV-v2"
)

check(
    "T17 Policy upgrade",
    original,
    False,
    "policy_changed",
    verifier=new_policy
)

reordered = dict(
    reversed(list(original.items()))
)

check(
    "T18 Reordered document keys",
    reordered,
    True
)

check(
    "T19 Numeric to Boolean modification",
    modified("birth_year", True),
    False,
    "token_mismatch"
)

document = deepcopy(original)

document["new_field"] = "unexpected"

check(
    "T20 Added field",
    document,
    False,
    "token_mismatch"
)

document = deepcopy(original)

document.pop("birth_year")

check(
    "T21 Removed field",
    document,
    False,
    "token_mismatch"
)

record(
    "T22 Payload extraction",
    extract_payload(original) == payload,
    "metadata removed"
)

try:

    state.issue(
        payload={
            **payload,
            "_revision": 99
        },
        document_id=1,
        profile_id="P01",
        profile_version=1,
        revision=1
    )

    record(
        "T23 Reject client metadata",
        False,
        "unexpected acceptance"
    )

except ValueError:

    record(
        "T23 Reject client metadata",
        True,
        "reserved metadata rejected"
    )

updated = deepcopy(payload)

updated["club"].append("music")

revision_two = state.issue(
    payload=updated,
    document_id=1,
    profile_id="P01",
    profile_version=1,
    revision=2
)

check(
    "T24 Newly issued revision",
    revision_two,
    True
)

record(
    "T25 Token changes after update",
    (
        revision_two["_validation_token"]
        != original["_validation_token"]
    ),
    "revision-specific token"
)

roundtrip = BSON.encode(original).decode()

check(
    "T26 BSON round-trip verification",
    roundtrip,
    True
)

check(
    "T27 Invalid token characters",
    modified("_validation_token", "z" * 64),
    False,
    "invalid_token_format"
)

passed = sum(
    row["passed"] for row in results
)

summary = {
    "total_tests": len(results),
    "passed": passed,
    "failed": len(results) - passed,
    "tests": results
}

OUTPUT.write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("\n" + "=" * 60)

print("Total tests:", len(results))
print("Passed:", passed)
print("Failed:", len(results) - passed)
print("Results saved:", OUTPUT)

if passed != len(results):
    raise SystemExit(1)

print("All trusted validation state tests passed")

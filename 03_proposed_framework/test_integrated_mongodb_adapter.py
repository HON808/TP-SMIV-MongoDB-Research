import sys
import json
import secrets

from pathlib import Path
from copy import deepcopy
from datetime import datetime

from pymongo import MongoClient

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0, str(ROOT / "03_proposed_framework/mongodb")
)

from setup_heterogeneous_database import (
    create_heterogeneous_collection,
    MONGO_URI,
    DATABASE_NAME
)

from heterogeneous_native_validator import (
    POLICY_VERSION
)

from integrated_mongodb_adapter import (
    IntegratedMongoDBAdapter,
    MODEL_CLASSES,
    INCREMENTAL_MODELS
)

from trusted_validation_state import (
    TrustedValidationState,
    extract_payload
)


DATA = ROOT / "02_datasets" / "heterogeneous"

OUTPUT = (
    ROOT / "05_results" / "reproduction_20261218"
    / "mongodb_integration"
    / "adapter_functional.json"
)


def load_json(name):

    return json.loads(
        (DATA / name).read_text(
            encoding="utf-8-sig"
        )
    )


clean = load_json(
    "clean_heterogeneous_1000.json"
)

manifest = load_json(
    "profile_manifest_1000.json"
)

profiles = {
    row["record_index"]: row["profile_id"]
    for row in manifest
}

indices = {
    profile_id: next(
        index
        for index, value in profiles.items()
        if value == profile_id
    )
    for profile_id in ("P01", "P02", "P03")
}

state = TrustedValidationState(
    secrets.token_bytes(32),
    POLICY_VERSION
)

results = []


def check(model, name, passed, actual):

    results.append({
        "model": model,
        "test": name,
        "passed": bool(passed),
        "actual": actual
    })

    print(
        "PASS" if passed else "FAIL",
        "|", model,
        "|", name,
        "|", actual
    )


def run_tests(collection, model):

    adapter = IntegratedMongoDBAdapter(
        collection,
        model,
        state
    )

    p01 = deepcopy(clean[indices["P01"]])
    p02 = deepcopy(clean[indices["P02"]])
    p03 = deepcopy(clean[indices["P03"]])

    incremental = model in INCREMENTAL_MODELS

    for doc_id, payload, profile_id in [
        (1, p01, "P01"),
        (2, p02, "P02"),
        (3, p03, "P03")
    ]:

        result = adapter.insert_document(
            payload,
            doc_id,
            profile_id
        )

        check(
            model,
            "Valid insert " + profile_id,
            result["accepted"],
            result["status"]
        )

        if not result["accepted"]:
            return

    stored = collection.find_one({"_id": 1})

    trusted, reason = state.verify(
        stored, "P01", 1
    )

    check(
        model,
        "Stored token verified",
        trusted,
        reason
    )

    invalid = deepcopy(p01)

    invalid["studentId"] = "INVALID_INSERT"

    invalid.pop("club")

    result = adapter.insert_document(
        invalid, 4, "P01"
    )

    check(
        model,
        "Invalid insert rejected",
        (
            result["status"]
            == "APPLICATION_REJECTED"
            and collection.find_one({"_id": 4})
            is None
        ),
        result["status"]
    )

    duplicate = deepcopy(p01)

    result = adapter.insert_document(
        duplicate, 5, "P01"
    )

    check(
        model,
        "Duplicate insert rejected",
        (
            not result["accepted"]
            and collection.find_one({"_id": 5})
            is None
        ),
        result["status"]
    )

    updated = deepcopy(p01)

    updated["club"].append("research_club")

    result = adapter.update_document(
        1, updated, 1
    )

    expected_mode = (
        "incremental"
        if incremental
        else "full_update"
    )

    check(
        model,
        "Valid club update",
        (
            result["accepted"]
            and result["mode"] == expected_mode
            and result["revision"] == 2
        ),
        {
            "status": result["status"],
            "mode": result["mode"],
            "rules": result["executed_rules"]
        }
    )

    stored = collection.find_one({"_id": 1})

    check(
        model,
        "Updated payload persisted",
        (
            extract_payload(stored) == updated
            and stored["_revision"] == 2
        ),
        stored["_revision"]
    )

    trusted, reason = state.verify(
        stored, "P01", 1
    )

    check(
        model,
        "Updated token verified",
        trusted,
        reason
    )

    if incremental:

        check(
            model,
            "Selective club rule execution",
            set(result["executed_rules"])
            == {"R02", "R05", "R10"},
            result["executed_rules"]
        )

    before = deepcopy(stored)

    invalid = deepcopy(updated)

    category = next(iter(invalid["courses"]))

    invalid["courses"][category]["secScore"] = (
        invalid["courses"][category]["secScore"]
        + 10
    )

    result = adapter.update_document(
        1, invalid, 2
    )

    check(
        model,
        "Invalid semantic update rejected",
        (
            not result["accepted"]
            and any(
                v["rule_id"] == "R04"
                for v in result["violations"]
            )
        ),
        result["status"]
    )

    check(
        model,
        "Rejected update leaves storage unchanged",
        collection.find_one({"_id": 1}) == before,
        "storage comparison"
    )

    duplicate = deepcopy(updated)

    duplicate["studentId"] = p02["studentId"]

    result = adapter.update_document(
        1, duplicate, 2
    )

    check(
        model,
        "Duplicate update rejected",
        (
            not result["accepted"]
            and any(
                v["rule_id"] == "R05"
                for v in result["violations"]
            )
        ),
        result["status"]
    )

    result = adapter.update_document(
        1, updated, 1
    )

    check(
        model,
        "Stale revision rejected",
        result["status"] == "REVISION_CONFLICT",
        result["status"]
    )

    result = adapter.update_document(
        999999, updated, 1
    )

    check(
        model,
        "Missing document rejected",
        result["status"] == "NOT_FOUND",
        result["status"]
    )

    collection.update_one(
        {"_id": 1},
        {
            "$set": {
                "_validation_token": "0" * 64
            }
        }
    )

    repaired = deepcopy(updated)

    repaired["club"].append("fallback_test")

    result = adapter.update_document(
        1, repaired, 2
    )

    expected_mode = (
        "full_fallback"
        if incremental
        else "full_update"
    )

    check(
        model,
        "Untrusted state triggers full validation",
        (
            result["accepted"]
            and result["trusted_state"] is False
            and result["mode"] == expected_mode
            and result["rules_executed"] == 9
        ),
        {
            "mode": result["mode"],
            "reason": result["trust_reason"],
            "rules": result["rules_executed"]
        }
    )

    stored = collection.find_one({"_id": 1})

    trusted, reason = state.verify(
        stored, "P01", 1
    )

    check(
        model,
        "Fallback restores trusted state",
        (
            trusted
            and stored["_revision"] == 3
        ),
        reason
    )

    academic = deepcopy(p02)

    academic["birth_year"] += 1

    result = adapter.update_document(
        2, academic, 1
    )

    check(
        model,
        "P02 valid update",
        result["accepted"],
        result["status"]
    )

    partial = deepcopy(p03)

    partial["club"].append("research_club")

    result = adapter.update_document(
        3, partial, 1
    )

    check(
        model,
        "P03 valid update",
        result["accepted"],
        result["status"]
    )

    try:

        adapter.update_document(
            1,
            {**repaired, "_revision": 999},
            3
        )

        rejected = False

    except ValueError:

        rejected = True

    check(
        model,
        "Client metadata injection rejected",
        rejected,
        "reserved metadata"
    )

    check(
        model,
        "Final document count",
        collection.count_documents({}) == 3,
        collection.count_documents({})
    )


with MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
) as client:

    client.admin.command("ping")

    db = client[DATABASE_NAME]

    run_id = datetime.now().strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    for model in MODEL_CLASSES:

        name = (
            "adapter_test_"
            + model.replace("-", "_")
            + "_"
            + run_id
        )

        collection = create_heterogeneous_collection(
            db, name
        )

        try:

            run_tests(collection, model)

        finally:

            collection.drop()


passed = sum(
    row["passed"] for row in results
)

summary = {
    "run_id": run_id,
    "total_tests": len(results),
    "passed": passed,
    "failed": len(results) - passed,
    "models": list(MODEL_CLASSES),
    "tests": results
}

OUTPUT.parent.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT.write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("\n" + "=" * 60)

print("Total tests:", len(results))
print("Passed:", passed)
print("Failed:", len(results) - passed)
print("Results saved:", OUTPUT)

if (
    passed != len(results)
    or len(results) != 124
):

    raise SystemExit(1)

print("All integrated adapter tests passed")

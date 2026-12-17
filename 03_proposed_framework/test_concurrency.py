import sys
import json
import secrets

from pathlib import Path
from copy import deepcopy
from datetime import datetime
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor

from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, WriteError

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0, str(ROOT / "03_proposed_framework/mongodb")
)

from setup_heterogeneous_database import (
    create_heterogeneous_collection,
    MONGO_URI,
    DATABASE_NAME
)

from heterogeneous_native_validator import POLICY_VERSION

from integrated_mongodb_adapter import (
    IntegratedMongoDBAdapter,
    MODEL_CLASSES
)

from trusted_validation_state import (
    TrustedValidationState,
    extract_payload
)


DATA = ROOT / "02_datasets" / "heterogeneous"

OUTPUT = (
    ROOT / "05_results" / "reproduction_20261218"
    / "mongodb_integration"
    / "concurrency_functional.json"
)

REPETITIONS = 10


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

p01_indices = [
    row["record_index"]
    for row in manifest
    if row["profile_id"] == "P01"
]

payload_a = deepcopy(clean[p01_indices[0]])
payload_b = deepcopy(clean[p01_indices[1]])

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


class SynchronizedAdapter(IntegratedMongoDBAdapter):

    def __init__(
        self,
        collection,
        model,
        trusted_state,
        barrier
    ):

        super().__init__(
            collection,
            model,
            trusted_state
        )

        self.barrier = barrier

    def _write(
        self,
        document,
        result,
        expected_revision=None
    ):

        self.barrier.wait(timeout=15)

        return super()._write(
            document,
            result,
            expected_revision
        )


def reset_documents(collection, model):

    collection.delete_many({})

    adapter = IntegratedMongoDBAdapter(
        collection,
        model,
        state
    )

    for doc_id, payload in [
        (1, payload_a),
        (2, payload_b)
    ]:

        result = adapter.insert_document(
            payload, doc_id, "P01"
        )

        if not result["accepted"]:

            raise RuntimeError(
                "Failed to initialize test documents"
            )


def concurrent_updates(
    collection,
    model,
    jobs
):

    barrier = Barrier(2)

    adapters = [
        SynchronizedAdapter(
            collection,
            model,
            state,
            barrier
        )
        for _ in range(2)
    ]

    with ThreadPoolExecutor(
        max_workers=2
    ) as executor:

        futures = [
            executor.submit(
                adapters[index].update_document,
                doc_id,
                payload,
                1
            )
            for index, (doc_id, payload)
            in enumerate(jobs)
        ]

        return [
            future.result(timeout=30)
            for future in futures
        ]


def test_revision_race(
    collection,
    model,
    repetition
):

    reset_documents(collection, model)

    candidate_a = deepcopy(payload_a)
    candidate_b = deepcopy(payload_a)

    candidate_a["club"].append(
        "writer_a"
    )

    candidate_b["birth_year"] += 1

    outcomes = concurrent_updates(
        collection,
        model,
        [
            (1, candidate_a),
            (1, candidate_b)
        ]
    )

    statuses = [
        row["status"]
        for row in outcomes
    ]

    stored = collection.find_one(
        {"_id": 1}
    )

    trusted, reason = state.verify(
        stored, "P01", 1
    )

    candidates = [
        candidate_a,
        candidate_b
    ]

    winners = [
        index
        for index, row in enumerate(outcomes)
        if row["accepted"]
    ]

    correct_payload = (
        len(winners) == 1
        and extract_payload(stored)
        == candidates[winners[0]]
    )

    passed = (
        statuses.count("ACCEPTED") == 1
        and statuses.count(
            "REVISION_CONFLICT"
        ) == 1
        and stored["_revision"] == 2
        and trusted
        and correct_payload
    )

    check(
        model,
        f"Revision race {repetition}",
        passed,
        {
            "statuses": statuses,
            "final_revision": stored["_revision"],
            "trusted": trusted,
            "correct_payload": correct_payload
        }
    )


def test_uniqueness_race(
    collection,
    model,
    repetition
):

    reset_documents(collection, model)

    candidate_a = deepcopy(payload_a)
    candidate_b = deepcopy(payload_b)

    shared_id = "CONCURRENT_SHARED_ID"

    candidate_a["studentId"] = shared_id
    candidate_b["studentId"] = shared_id

    outcomes = concurrent_updates(
        collection,
        model,
        [
            (1, candidate_a),
            (2, candidate_b)
        ]
    )

    statuses = [
        row["status"]
        for row in outcomes
    ]

    matching = collection.count_documents({
        "studentId": shared_id
    })

    stored = [
        collection.find_one({"_id": doc_id})
        for doc_id in (1, 2)
    ]

    originals = [
        payload_a,
        payload_b
    ]

    candidates = [
        candidate_a,
        candidate_b
    ]

    correct_storage = True

    for index, document in enumerate(stored):

        accepted = outcomes[index]["accepted"]

        expected_payload = (
            candidates[index]
            if accepted
            else originals[index]
        )

        expected_revision = (
            2 if accepted else 1
        )

        trusted, _ = state.verify(
            document, "P01", 1
        )

        correct_storage = (
            correct_storage
            and trusted
            and document["_revision"]
            == expected_revision
            and extract_payload(document)
            == expected_payload
        )

    passed = (
        statuses.count("ACCEPTED") == 1
        and statuses.count(
            "DATABASE_DUPLICATE"
        ) == 1
        and matching == 1
        and correct_storage
    )

    check(
        model,
        f"Uniqueness race {repetition}",
        passed,
        {
            "statuses": statuses,
            "matching_student_ids": matching,
            "correct_storage": correct_storage
        }
    )


def test_native_enforcement(
    collection,
    model
):

    reset_documents(collection, model)

    before = collection.find_one(
        {"_id": 1}
    )

    category = next(
        iter(before["courses"])
    )

    field = (
        "courses."
        + category
        + ".secScore"
    )

    rejected = False

    try:

        collection.update_one(
            {"_id": 1},
            {
                "$set": {
                    field: (
                        before["courses"]
                        [category]["secScore"]
                        + 10
                    )
                }
            }
        )

    except WriteError as exc:

        if exc.code != 121:
            raise

        rejected = True

    check(
        model,
        "Direct invalid semantic write",
        (
            rejected
            and collection.find_one(
                {"_id": 1}
            ) == before
        ),
        "Native semantic enforcement"
    )

    rejected = False

    try:

        collection.update_one(
            {"_id": 1},
            {"$unset": {"club": ""}}
        )

    except WriteError as exc:

        if exc.code != 121:
            raise

        rejected = True

    check(
        model,
        "Direct invalid structural write",
        (
            rejected
            and collection.find_one(
                {"_id": 1}
            ) == before
        ),
        "Native structural enforcement"
    )

    rejected = False

    try:

        collection.update_one(
            {"_id": 1},
            {
                "$set": {
                    "studentId":
                        payload_b["studentId"]
                }
            }
        )

    except DuplicateKeyError:

        rejected = True

    check(
        model,
        "Direct duplicate write",
        (
            rejected
            and collection.find_one(
                {"_id": 1}
            ) == before
        ),
        "Native unique index enforcement"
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
            "concurrency_test_"
            + model.replace("-", "_")
            + "_"
            + run_id
        )

        collection = create_heterogeneous_collection(
            db, name
        )

        try:

            for repetition in range(
                1, REPETITIONS + 1
            ):

                test_revision_race(
                    collection,
                    model,
                    repetition
                )

                test_uniqueness_race(
                    collection,
                    model,
                    repetition
                )

            test_native_enforcement(
                collection,
                model
            )

        finally:

            collection.drop()


passed = sum(
    row["passed"] for row in results
)

expected = len(MODEL_CLASSES) * (
    REPETITIONS * 2 + 3
)

summary = {
    "run_id": run_id,
    "models": list(MODEL_CLASSES),
    "race_repetitions": REPETITIONS,
    "total_tests": len(results),
    "passed": passed,
    "failed": len(results) - passed,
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

print("Expected tests:", expected)
print("Total tests:", len(results))
print("Passed:", passed)
print("Failed:", len(results) - passed)
print("Results saved:", OUTPUT)

if (
    passed != len(results)
    or len(results) != expected
):

    raise SystemExit(1)

print("All concurrency tests passed")

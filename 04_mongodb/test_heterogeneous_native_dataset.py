import json
import copy
import time
import math
import statistics

from pathlib import Path
from datetime import datetime
from collections import Counter

from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, WriteError

from setup_heterogeneous_database import (
    create_heterogeneous_collection,
    DATABASE_NAME,
    MONGO_URI
)

from heterogeneous_native_validator import (
    POLICY_VERSION,
    get_profile
)


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT / "02_datasets" / "heterogeneous"

RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

OUTPUT = (
    ROOT / "06_results" / "mongodb_integration"
    / "native_dataset" / RUN_ID
)

OUTPUT.mkdir(parents=True, exist_ok=False)


def load_json(filename):

    return json.loads(
        (DATA_DIR / filename).read_text(
            encoding="utf-8-sig"
        )
    )


def save_json(filename, data):

    (OUTPUT / filename).write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


clean = load_json("clean_heterogeneous_1000.json")

corrupted = load_json(
    "corrupted_heterogeneous_1000.json"
)

manifest = load_json("profile_manifest_1000.json")

ground_truth = load_json(
    "ground_truth_heterogeneous_1000.json"
)

profiles = {
    row["record_index"]: row["profile_id"]
    for row in manifest
}

truth = {
    row["record_index"]: row
    for row in ground_truth
}


assert len(clean) == len(corrupted) == 1000

assert len(manifest) == len(profiles) == 1000

assert set(profiles) == set(range(1000))

assert len(ground_truth) == len(truth) == 100

assert set(truth) == {
    i for i in range(1000)
    if clean[i] != corrupted[i]
}

assert len({
    row["studentId"] for row in clean
}) == 1000


normal_indices = [
    i for i in range(1000)
    if i not in truth
]

insertion_order = normal_indices + sorted(truth)


def prepare_document(document, index):

    result = copy.deepcopy(document)

    profile_id = profiles[index]

    profile = get_profile(profile_id)

    result["_id"] = index
    result["_profile_id"] = profile_id
    result["_profile_version"] = profile.version
    result["_revision"] = 1
    result["_validation_policy"] = POLICY_VERSION

    return result


def divide(a, b):

    return a / b if b else None


def p95(values):

    ordered = sorted(values)

    return ordered[
        math.ceil(len(ordered) * 0.95) - 1
    ]


def run_dataset(db, dataset_name, dataset):

    collection_name = (
        f"heterogeneous_{dataset_name}_{RUN_ID}"
    )

    collection = create_heterogeneous_collection(
        db, collection_name
    )

    records = []
    errors = []

    confusion = Counter()

    rule_total = Counter()
    rule_detected = Counter()

    profile_counts = {}

    latencies = []

    batch_start = time.perf_counter()

    for index in insertion_order:

        document = prepare_document(
            dataset[index], index
        )

        profile_id = profiles[index]

        expected_invalid = (
            dataset_name == "corrupted"
            and index in truth
        )

        expected_rule = (
            truth[index]["rule_id"]
            if expected_invalid
            else None
        )

        error_code = None

        start = time.perf_counter()

        try:

            collection.insert_one(document)

            accepted = True

        except DuplicateKeyError as e:

            accepted = False
            error_code = e.code

        except WriteError as e:

            if e.code != 121:
                raise

            accepted = False
            error_code = e.code

        latency = (
            time.perf_counter() - start
        ) * 1000

        latencies.append(latency)

        if expected_invalid:

            outcome = "FN" if accepted else "TP"

            rule_total[expected_rule] += 1

            if not accepted:

                rule_detected[expected_rule] += 1

        else:

            outcome = "TN" if accepted else "FP"

        confusion[outcome] += 1

        if profile_id not in profile_counts:

            profile_counts[profile_id] = Counter()

        profile_counts[profile_id][outcome] += 1

        correct = outcome in ("TP", "TN")

        expected_code = (
            11000 if expected_rule == "R05"
            else 121 if expected_invalid
            else None
        )

        error_code_matches = (
            error_code == expected_code
        )

        row = {
            "record_index": index,
            "profile_id": profile_id,
            "expected_invalid": expected_invalid,
            "injected_rule": expected_rule,
            "accepted": accepted,
            "outcome": outcome,
            "error_code": error_code,
            "expected_error_code": expected_code,
            "error_code_matches": error_code_matches,
            "latency_ms": latency,
            "correct": correct
        }

        records.append(row)

        if not correct or not error_code_matches:

            errors.append(row)

    batch_ms = (
        time.perf_counter() - batch_start
    ) * 1000

    tp = confusion["TP"]
    tn = confusion["TN"]
    fp = confusion["FP"]
    fn = confusion["FN"]

    stored_ids = {
        row["_id"]
        for row in collection.find({}, {"_id": 1})
    }

    expected_stored_ids = {
        row["record_index"]
        for row in records
        if row["accepted"]
    }

    storage_matches = (
        stored_ids == expected_stored_ids
    )

    rule_results = []

    for rule_id in sorted(rule_total):

        rule_results.append({
            "rule_id": rule_id,
            "injected": rule_total[rule_id],
            "rejected": rule_detected[rule_id],
            "missed": (
                rule_total[rule_id]
                - rule_detected[rule_id]
            ),
            "detection_rate": divide(
                rule_detected[rule_id],
                rule_total[rule_id]
            )
        })

    summary = {
        "dataset": dataset_name,
        "collection": collection_name,
        "submitted": len(dataset),
        "accepted": tn + fn,
        "rejected": tp + fp,
        "stored_records": len(stored_ids),
        "storage_matches": storage_matches,
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "precision": divide(tp, tp + fp),
        "recall": divide(tp, tp + fn),
        "f1_score": divide(
            2 * tp, 2 * tp + fp + fn
        ),
        "accuracy": divide(
            tp + tn, len(dataset)
        ),
        "mean_latency_ms": statistics.mean(latencies),
        "p95_latency_ms": p95(latencies),
        "batch_time_ms": batch_ms,
        "throughput_records_sec": (
            len(dataset) / (batch_ms / 1000)
        ),
        "error_count": len(errors),
        "profile_results": {
            key: dict(value)
            for key, value in profile_counts.items()
        },
        "rule_results": rule_results
    }

    save_json(
        dataset_name + "_summary.json",
        summary
    )

    save_json(
        dataset_name + "_raw.json",
        records
    )

    save_json(
        dataset_name + "_errors.json",
        errors
    )

    print("\nDataset:", dataset_name)

    print("Submitted:", len(dataset))
    print("Accepted:", tn + fn)
    print("Rejected:", tp + fp)
    print("Stored records:", len(stored_ids))
    print("Storage matches:", storage_matches)

    print("TP:", tp, "TN:", tn)
    print("FP:", fp, "FN:", fn)

    print("Accuracy:", summary["accuracy"])
    print("Precision:", summary["precision"])
    print("Recall:", summary["recall"])
    print("F1:", summary["f1_score"])

    print("Mean latency:", summary["mean_latency_ms"])
    print("P95 latency:", summary["p95_latency_ms"])

    print("Errors:", len(errors))

    print("\nProfile results:")

    for key, value in profile_counts.items():

        print(key, dict(value))

    print("\nRule results:")

    for row in rule_results:

        print(
            row["rule_id"],
            row["rejected"],
            "/",
            row["injected"]
        )

    return summary


with MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
) as client:

    client.admin.command("ping")

    db = client[DATABASE_NAME]

    print("Heterogeneous Native MongoDB Experiment")

    print("Run ID:", RUN_ID)

    print(
        "MongoDB version:",
        client.server_info()["version"]
    )

    print("Application validation: Disabled")

    print("Insertion order: Unchanged records first")

    warmup = create_heterogeneous_collection(
        db, "heterogeneous_warmup_" + RUN_ID
    )

    for index in range(50):

        warmup.insert_one(
            prepare_document(clean[index], index)
        )

    warmup.drop()

    print("Warm-up completed")

    summaries = [
        run_dataset(db, "clean", clean),
        run_dataset(db, "corrupted", corrupted)
    ]

    total_errors = sum(
        row["error_count"]
        for row in summaries
    )

    final = {
        "run_id": RUN_ID,
        "mongodb_version":
            client.server_info()["version"],
        "repetitions": 1,
        "warmup_documents": 50,
        "application_validation": False,
        "total_submitted": 2000,
        "total_errors": total_errors,
        "datasets": summaries
    }

    save_json("experiment_summary.json", final)

    print("\n" + "=" * 60)

    print("Total submitted: 2000")
    print("Total errors:", total_errors)

    print("Results saved to:", OUTPUT)

    if total_errors or not all(
        row["storage_matches"]
        for row in summaries
    ):

        raise SystemExit(1)

    print("All heterogeneous dataset tests passed")

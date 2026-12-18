import sys
import csv
import json
import math
import time
import random
import secrets
import statistics

from pathlib import Path
from datetime import datetime
from copy import deepcopy

from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, WriteError

ROOT = Path(__file__).resolve().parents[1]

FRAMEWORK = ROOT / "03_proposed_framework"

sys.path.insert(0, str(FRAMEWORK))
sys.path.insert(0, str(ROOT / "03_proposed_framework/mongodb"))

from integrated_mongodb_adapter import (
    IntegratedMongoDBAdapter,
    MODEL_CLASSES
)

from trusted_validation_state import (
    TrustedValidationState,
    extract_payload
)

from setup_heterogeneous_database import (
    create_heterogeneous_collection,
    MONGO_URI,
    DATABASE_NAME
)

from heterogeneous_native_validator import POLICY_VERSION
from schema_profiler import get_profile

REPETITIONS = 5
WARMUP = 100
SEED = 42

MODELS = ["M2-H"] + list(MODEL_CLASSES)

RUN_ID = datetime.now().strftime(
    "%Y%m%d_%H%M%S_%f"
)

OUTPUT = (
    ROOT / "05_results" / "reproduction_runs" /
    "mongodb_end_to_end" / RUN_ID
)

OUTPUT.mkdir(parents=True, exist_ok=True)

# Reuse the previously verified workload.

source_file = FRAMEWORK / "test_update_equivalence.py"

source = source_file.read_text(
    encoding="utf-8-sig"
)

marker = "\nresults = []"

assert marker in source

namespace = {
    "__file__": str(source_file),
    "__name__": "workload_preparation"
}

exec(
    compile(
        source.split(marker, 1)[0],
        str(source_file),
        "exec"
    ),
    namespace
)

clean = namespace["clean"]
profiles = namespace["profiles"]
workload = namespace["workload"]

assert len(clean) == 1000
assert len(workload) == 1100

state = TrustedValidationState(
    secrets.token_bytes(32),
    POLICY_VERSION
)

STAGES = [
    "read",
    "trust_verification",
    "validation",
    "token_issuance",
    "database_write",
    "end_to_end"
]


def elapsed(start):

    return (time.perf_counter() - start) * 1000


def p95(values):

    return sorted(values)[
        math.ceil(len(values) * 0.95) - 1
    ]


def native_document(payload, index, revision):

    profile_id = profiles[index]

    document = deepcopy(payload)

    document.update({
        "_id": index,
        "_profile_id": profile_id,
        "_profile_version": get_profile(
            profile_id
        ).version,
        "_revision": revision,
        "_validation_policy": POLICY_VERSION
    })

    return document


def reset_collection(collection, model):

    collection.delete_many({})

    documents = []

    for index, payload in enumerate(clean):

        profile_id = profiles[index]

        if model == "M2-H":

            document = native_document(
                payload, index, 1
            )

        else:

            document = state.issue(
                payload=payload,
                document_id=index,
                profile_id=profile_id,
                profile_version=get_profile(
                    profile_id
                ).version,
                revision=1
            )

        documents.append(document)

    collection.insert_many(documents)

    assert collection.count_documents({}) == 1000


def native_update(collection, item):

    start = time.perf_counter()

    timing = {
        stage: 0.0 for stage in STAGES
    }

    index = item["record_index"]

    stage = time.perf_counter()

    old = collection.find_one({"_id": index})

    timing["read"] = elapsed(stage)

    result = {
        "accepted": False,
        "status": None,
        "mode": "native_only",
        "rules_executed": None,
        "executed_rules": [],
        "violations": [],
        "timing_ms": timing,
        "trusted_state": None,
        "fallback_reason": None
    }

    if old is None:

        result["status"] = "NOT_FOUND"

    elif old["_revision"] != 1:

        result["status"] = "REVISION_CONFLICT"

    else:

        document = native_document(
            item["new_document"],
            index,
            2
        )

        stage = time.perf_counter()

        try:

            outcome = collection.replace_one(
                {
                    "_id": index,
                    "_revision": 1
                },
                document,
                upsert=False
            )

            if outcome.matched_count == 1:

                result["accepted"] = True
                result["status"] = "ACCEPTED"

            else:

                result["status"] = (
                    "REVISION_CONFLICT"
                )

        except DuplicateKeyError:

            result["status"] = "DATABASE_DUPLICATE"

        except WriteError as exc:

            if exc.code != 121:
                raise

            result["status"] = "DATABASE_VALIDATION"

        finally:

            timing["database_write"] = elapsed(stage)

    timing["end_to_end"] = elapsed(start)

    return result


def execute(collection, model, adapter, item):

    if model == "M2-H":

        return native_update(collection, item)

    return adapter.update_document(
        document_id=item["record_index"],
        new_payload=item["new_document"],
        expected_revision=1,
        profile_id=profiles[item["record_index"]]
    )


def verify_storage(collection, model, item, result):

    index = item["record_index"]

    stored = collection.find_one({"_id": index})

    if stored is None:
        return False

    if item["expected_valid"]:

        expected_payload = item["new_document"]
        expected_revision = 2

    else:

        expected_payload = clean[index]
        expected_revision = 1

    correct = (
        extract_payload(stored) == expected_payload
        and stored["_revision"] == expected_revision
        and stored["_profile_id"] == profiles[index]
    )

    if model != "M2-H":

        trusted, reason = state.verify(
            stored,
            profiles[index],
            get_profile(profiles[index]).version
        )

        correct = correct and trusted

    return correct


def summarize(rows, repetition, model):

    tp = sum(
        not r["expected_valid"]
        and not r["accepted"]
        for r in rows
    )

    tn = sum(
        r["expected_valid"]
        and r["accepted"]
        for r in rows
    )

    fp = sum(
        r["expected_valid"]
        and not r["accepted"]
        for r in rows
    )

    fn = sum(
        not r["expected_valid"]
        and r["accepted"]
        for r in rows
    )

    times = [
        r["external_latency_ms"] for r in rows
    ]

    summary = {
        "model": model,
        "repetition": repetition,
        "operations": len(rows),
        "correct": sum(r["correct"] for r in rows),
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "accuracy": (tp + tn) / len(rows),
        "precision": (
            tp / (tp + fp) if tp + fp else None
        ),
        "recall": (
            tp / (tp + fn) if tp + fn else None
        ),
        "f1_score": (
            2 * tp / (2 * tp + fp + fn)
            if 2 * tp + fp + fn else None
        ),
        "mean_latency_ms": statistics.mean(times),
        "median_latency_ms": statistics.median(times),
        "p95_latency_ms": p95(times),
        "operation_latency_sd_ms": statistics.stdev(times),
        "effective_operation_rate": (
            len(rows) * 1000 / sum(times)
        ),
        "rules_executed": (
            None if model == "M2-H"
            else sum(r["rules_executed"] for r in rows)
        ),
        "fallback_count": sum(
            r["mode"] == "full_fallback"
            for r in rows
        ),
        "persistence_errors": sum(
            not r["storage_correct"] for r in rows
        )
    }

    for stage in STAGES:

        summary["mean_" + stage + "_ms"] = (
            statistics.mean(
                r["timing_ms"][stage] for r in rows
            )
        )

    for group in ["valid_updates", "invalid_updates"]:

        group_times = [
            r["external_latency_ms"]
            for r in rows
            if r["group"] == group
        ]

        summary[group + "_mean_ms"] = (
            statistics.mean(group_times)
        )

        summary[group + "_p95_ms"] = p95(group_times)

    return summary


def save_json(filename, data):

    (OUTPUT / filename).write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )


def save_csv(filename, rows):

    with open(
        OUTPUT / filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f, fieldnames=list(rows[0])
        )

        writer.writeheader()
        writer.writerows(rows)


raw = []
summaries = []
errors = []
orders = []

with MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
) as client:

    client.admin.command("ping")

    db = client[DATABASE_NAME]

    mongodb_version = client.server_info()["version"]

    print("MongoDB version:", mongodb_version)
    print("Models:", MODELS)
    print("Workload:", len(workload))

    for repetition in range(1, REPETITIONS + 1):

        offset = (repetition - 1) % len(MODELS)

        model_order = MODELS[offset:] + MODELS[:offset]

        rng = random.Random(SEED + repetition)

        invalid = [
            item for item in workload
            if not item["expected_valid"]
        ]

        valid = [
            item for item in workload
            if item["expected_valid"]
        ]

        rng.shuffle(invalid)
        rng.shuffle(valid)

        ordered_workload = invalid + valid

        warmup_items = invalid[:10] + valid[:90]

        orders.append({
            "repetition": repetition,
            "model_order": model_order
        })

        print("\n" + "=" * 65)
        print("Repetition:", repetition, "/", REPETITIONS)

        for model in model_order:

            name = (
                "e2e_" + RUN_ID + "_"
                + str(repetition) + "_"
                + model.replace("-", "_")
            )

            collection = create_heterogeneous_collection(
                db, name
            )

            try:

                adapter = (
                    None if model == "M2-H"
                    else IntegratedMongoDBAdapter(
                        collection, model, state
                    )
                )

                reset_collection(collection, model)

                for item in warmup_items:

                    result = execute(
                        collection, model, adapter, item
                    )

                    if (
                        result["accepted"]
                        != item["expected_valid"]
                    ):
                        raise RuntimeError(
                            "Warm-up correctness failure"
                        )

                reset_collection(collection, model)

                rows = []

                for position, item in enumerate(
                    ordered_workload
                ):

                    start = time.perf_counter()

                    result = execute(
                        collection, model, adapter, item
                    )

                    external_ms = elapsed(start)

                    storage_correct = verify_storage(
                        collection, model, item, result
                    )

                    detected = {
                        v["rule_id"]
                        for v in result["violations"]
                    }

                    expected_rule = item["expected_rule"]

                    rule_correct = (
                        model == "M2-H"
                        or expected_rule is None
                        or expected_rule in detected
                    )

                    expected_status = (
                        result["status"] == "ACCEPTED"
                        if item["expected_valid"]
                        else result["status"] in (
                            "APPLICATION_REJECTED",
                            "DATABASE_VALIDATION",
                            "DATABASE_DUPLICATE"
                        )
                    )

                    correct = (
                        result["accepted"]
                        == item["expected_valid"]
                        and storage_correct
                        and rule_correct
                        and expected_status
                    )

                    row = {
                        "model": model,
                        "repetition": repetition,
                        "position": position,
                        "record_index": item["record_index"],
                        "profile_id": profiles[
                            item["record_index"]
                        ],
                        "group": item["group"],
                        "operation": item["operation"],
                        "expected_valid": item["expected_valid"],
                        "expected_rule": expected_rule,
                        "accepted": result["accepted"],
                        "status": result["status"],
                        "mode": result["mode"],
                        "trusted_state": result["trusted_state"],
                        "fallback_reason": result["fallback_reason"],
                        "rules_executed": result["rules_executed"],
                        "executed_rules": result["executed_rules"],
                        "detected_rules": sorted(detected),
                        "rule_correct": rule_correct,
                        "storage_correct": storage_correct,
                        "correct": correct,
                        "external_latency_ms": external_ms,
                        "timing_ms": result["timing_ms"]
                    }

                    rows.append(row)

                    if not correct:
                        errors.append(row)

                assert collection.count_documents({}) == 1000

                raw.extend(rows)

                summary = summarize(
                    rows, repetition, model
                )

                summaries.append(summary)

                print(
                    model,
                    "| Correct:", summary["correct"],
                    "/", len(rows),
                    "| Mean:", round(
                        summary["mean_latency_ms"], 6
                    ),
                    "ms | P95:", round(
                        summary["p95_latency_ms"], 6
                    ),
                    "| Rules:", summary["rules_executed"],
                    "| Persistence errors:",
                    summary["persistence_errors"]
                )

                # Save checkpoint after each model.

                save_json("raw_operations.json", raw)
                save_json("correctness_errors.json", errors)
                save_csv("per_run_summary.csv", summaries)

                if summary["correct"] != len(rows):

                    raise RuntimeError(
                        "Benchmark correctness failure"
                    )

            finally:

                collection.drop()


aggregate = []

for model in MODELS:

    rows = [
        r for r in summaries
        if r["model"] == model
    ]

    means = [
        r["mean_latency_ms"] for r in rows
    ]

    result = {
        "model": model,
        "repetitions": len(rows),
        "total_operations": sum(
            r["operations"] for r in rows
        ),
        "correct_operations": sum(
            r["correct"] for r in rows
        ),
        "mean_latency_ms": statistics.mean(means),
        "between_run_sd_ms": statistics.stdev(means),
        "mean_p95_latency_ms": statistics.mean(
            r["p95_latency_ms"] for r in rows
        ),
        "mean_effective_operation_rate": statistics.mean(
            r["effective_operation_rate"] for r in rows
        ),
        "mean_rules_per_run": (
            None if model == "M2-H"
            else statistics.mean(
                r["rules_executed"] for r in rows
            )
        ),
        "accuracy": statistics.mean(
            r["accuracy"] for r in rows
        ),
        "precision": statistics.mean(
            r["precision"] for r in rows
        ),
        "recall": statistics.mean(
            r["recall"] for r in rows
        ),
        "f1_score": statistics.mean(
            r["f1_score"] for r in rows
        ),
        "persistence_errors": sum(
            r["persistence_errors"] for r in rows
        ),
        "fallback_count": sum(
            r["fallback_count"] for r in rows
        )
    }

    for stage in STAGES:

        key = "mean_" + stage + "_ms"

        result[key] = statistics.mean(
            r[key] for r in rows
        )

    for group in ["valid_updates", "invalid_updates"]:

        for metric in ["mean_ms", "p95_ms"]:

            key = group + "_" + metric

            result[key] = statistics.mean(
                r[key] for r in rows
            )

    aggregate.append(result)


save_json("aggregate_summary.json", aggregate)
save_csv("aggregate_summary.csv", aggregate)

save_json("experiment_config.json", {
    "run_id": RUN_ID,
    "seed": SEED,
    "mongodb_version": mongodb_version,
    "models": MODELS,
    "repetitions": REPETITIONS,
    "warmup_per_model_per_run": WARMUP,
    "initial_documents": len(clean),
    "operations_per_run": len(workload),
    "total_measured_operations": len(raw),
    "native_validation": True,
    "unique_index": True,
    "revision_control": True,
    "database_io_included": True,
    "workload_order": "invalid first, valid second",
    "model_orders": orders,
    "storage_verification_in_timing": False,
    "collection_reset_in_timing": False,
    "native_baseline_hmac": False,
    "correctness_errors": len(errors)
})

print("\n" + "=" * 70)
print("FINAL END-TO-END SUMMARY")

for row in aggregate:

    print(
        row["model"],
        "| Mean:", round(row["mean_latency_ms"], 6),
        "| SD:", round(row["between_run_sd_ms"], 6),
        "| P95:", round(row["mean_p95_latency_ms"], 6),
        "| Rules:", row["mean_rules_per_run"],
        "| Accuracy:", row["accuracy"],
        "| F1:", row["f1_score"]
    )

print("\nMeasured operations:", len(raw))
print("Correctness errors:", len(errors))
print("Results saved:", OUTPUT)

assert len(raw) == (
    len(MODELS) * REPETITIONS * len(workload)
)

if errors:
    raise SystemExit(1)

print("End-to-end benchmark completed successfully")


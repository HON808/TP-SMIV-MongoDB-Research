import sys
import json
import csv
import time
import math
import statistics

from pathlib import Path
from datetime import datetime
from collections import Counter

from pymongo import MongoClient, ASCENDING

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0, str(ROOT / "03_proposed_framework/mongodb")
)

from native_validator import build_native_validator
from mongodb_adapter import MongoDBAdapter


DATA_DIR = ROOT / "02_datasets" / "synthetic"

RUN_ID = datetime.now().strftime(
    "%Y%m%d_%H%M%S_%f"
)

RESULT_DIR = (
    ROOT / "05_results" / "reproduction_runs" /
    "full_validation" / RUN_ID
)

RESULT_DIR.mkdir(parents=True, exist_ok=False)

REPETITIONS = 5


def load_json(filename):

    with open(
        DATA_DIR / filename,
        encoding="utf-8-sig"
    ) as f:

        return json.load(f)


clean = load_json("clean_1000.json")
corrupted = load_json("corrupted_1000.json")
truth = load_json("ground_truth_1000.json")

truth_map = {
    item["record_index"]: item
    for item in truth
}

assert len(clean) == len(corrupted) == 1000
assert len(truth_map) == len(truth) == 100
assert all(0 <= i < len(clean) for i in truth_map)

insertion_order = [
    i for i in range(len(clean))
    if i not in truth_map
] + sorted(truth_map)

client = MongoClient(
    "mongodb://127.0.0.1:27017",
    serverSelectionTimeoutMS=5000
)

client.admin.command("ping")

db = client["tp_smiv_research"]


def create_collection(name):

    collection = db.create_collection(
        name,
        validator=build_native_validator(),
        validationLevel="strict",
        validationAction="error"
    )

    collection.create_index(
        [("studentId", ASCENDING)],
        unique=True,
        name="unique_student_id"
    )

    return collection


def divide(a, b):

    return a / b if b else None


def p95(values):

    values = sorted(values)

    return values[
        math.ceil(len(values) * 0.95) - 1
    ]


def save_csv(filename, rows):

    if not rows:
        return

    with open(
        RESULT_DIR / filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def run_experiment(name, dataset, run):

    collection = create_collection(
        f"full_{name}_{RUN_ID}_r{run}"
    )

    adapter = MongoDBAdapter(collection)

    records = []

    tp = fp = tn = fn = 0

    app_rejections = 0
    db_rejections = 0

    app_latencies = []
    write_latencies = []
    total_latencies = []
    rule_counts = []

    rule_total = Counter()
    rule_detected = Counter()
    rule_rejected = Counter()

    batch_start = time.perf_counter()

    for index in insertion_order:

        document = dataset[index]

        expected_invalid = (
            name == "corrupted"
            and index in truth_map
        )

        expected_rule = (
            truth_map[index]["rule_id"]
            if expected_invalid
            else None
        )

        result = adapter.insert_document(document)

        accepted = result["accepted"]

        detected_rules = {
            v["rule_id"]
            for v in result["report"]["violations"]
        }

        if expected_invalid:

            rule_total[expected_rule] += 1

            if expected_rule in detected_rules:

                rule_detected[expected_rule] += 1

            if not accepted:

                tp += 1
                rule_rejected[expected_rule] += 1

            else:

                fn += 1

        else:

            if accepted:
                tn += 1
            else:
                fp += 1

        if result["rejection_stage"] == "application":

            app_rejections += 1

        elif result["rejection_stage"] == "mongodb":

            db_rejections += 1

        app_latencies.append(
            result["application_validation_ms"]
        )

        total_latencies.append(
            result["end_to_end_ms"]
        )

        if result["mongodb_write_ms"] is not None:

            write_latencies.append(
                result["mongodb_write_ms"]
            )

        rule_counts.append(
            result["report"]["rules_executed"]
        )

        records.append({
            "record_index": index,
            "studentId": document["studentId"],
            "expected_invalid": expected_invalid,
            "expected_rule": expected_rule,
            **result
        })

    batch_time = (
        time.perf_counter() - batch_start
    ) * 1000

    stored_records = collection.count_documents({})

    assert stored_records == tn + fn

    summary = {
        "dataset": name,
        "run": run,
        "submitted": len(dataset),
        "accepted": tn + fn,
        "rejected": tp + fp,
        "stored_records": stored_records,
        "application_rejections": app_rejections,
        "mongodb_rejections": db_rejections,
        "TP": tp,
        "FP": fp,
        "TN": tn,
        "FN": fn,
        "precision": divide(tp, tp + fp),
        "recall": divide(tp, tp + fn),
        "f1_score": divide(
            2 * tp, 2 * tp + fp + fn
        ),
        "accuracy": (tp + tn) / len(dataset),
        "mean_application_ms":
            statistics.mean(app_latencies),
        "p95_application_ms":
            p95(app_latencies),
        "mean_mongodb_write_ms": (
            statistics.mean(write_latencies)
            if write_latencies else None
        ),
        "mongodb_write_attempts":
            len(write_latencies),
        "mean_end_to_end_ms":
            statistics.mean(total_latencies),
        "p95_end_to_end_ms":
            p95(total_latencies),
        "total_time_ms": batch_time,
        "throughput_records_sec":
            len(dataset) / (batch_time / 1000),
        "mean_rules_executed":
            statistics.mean(rule_counts),
        "total_rules_executed":
            sum(rule_counts)
    }

    rule_results = []

    for rule_id in sorted(rule_total):

        rule_results.append({
            "dataset": name,
            "run": run,
            "rule_id": rule_id,
            "injected": rule_total[rule_id],
            "correct_rule_detected":
                rule_detected[rule_id],
            "record_rejected":
                rule_rejected[rule_id],
            "rule_detection_rate":
                rule_detected[rule_id] /
                rule_total[rule_id]
        })

    output = RESULT_DIR / (
        f"{name}_run_{run}.json"
    )

    with open(output, "w", encoding="utf-8") as f:

        json.dump({
            "summary": summary,
            "rule_results": rule_results,
            "records": records
        }, f, indent=2, ensure_ascii=False)

    print("\nDataset:", name)
    print("Run:", run)
    print("Accepted:", summary["accepted"])
    print("Rejected:", summary["rejected"])
    print("Application rejections:", app_rejections)
    print("MongoDB rejections:", db_rejections)
    print("TP:", tp, "FP:", fp, "TN:", tn, "FN:", fn)
    print("Precision:", summary["precision"])
    print("Recall:", summary["recall"])
    print("F1-score:", summary["f1_score"])

    print(
        "Application latency:",
        round(summary["mean_application_ms"], 4),
        "ms"
    )

    print(
        "End-to-end latency:",
        round(summary["mean_end_to_end_ms"], 4),
        "ms"
    )

    print(
        "Throughput:",
        round(summary["throughput_records_sec"], 2),
        "records/sec"
    )

    print(
        "Mean rules executed:",
        summary["mean_rules_executed"],
        flush=True
    )

    return summary, rule_results


all_results = []
all_rules = []

try:

    print("M3 Full Validation Experiment")
    print("Run ID:", RUN_ID)
    print("MongoDB version:", client.server_info()["version"])

    warmup = create_collection(
        f"full_warmup_{RUN_ID}"
    )

    warmup_adapter = MongoDBAdapter(warmup)

    for document in clean[:50]:

        result = warmup_adapter.insert_document(document)

        assert result["accepted"]

    warmup.drop()

    print("Warm-up completed", flush=True)

    datasets = [
        ("clean", clean),
        ("corrupted", corrupted)
    ]

    for run in range(1, REPETITIONS + 1):

        order = (
            datasets if run % 2 == 1
            else list(reversed(datasets))
        )

        for name, dataset in order:

            summary, rules = run_experiment(
                name, dataset, run
            )

            all_results.append(summary)
            all_rules.extend(rules)

    save_csv(
        "full_all_runs.csv",
        all_results
    )

    save_csv(
        "full_rule_results.csv",
        all_rules
    )

    summaries = []

    for name, _ in datasets:

        rows = [
            row for row in all_results
            if row["dataset"] == name
        ]

        summary = {
            "dataset": name,
            "repetitions": len(rows)
        }

        for metric in rows[0]:

            if metric in ("dataset", "run"):
                continue

            values = [
                row[metric]
                for row in rows
                if row[metric] is not None
            ]

            summary["mean_" + metric] = (
                statistics.mean(values)
                if values else None
            )

            summary["std_" + metric] = (
                statistics.stdev(values)
                if len(values) > 1 else None
            )

        summaries.append(summary)

    save_csv("full_summary.csv", summaries)

    print("\n" + "=" * 60)
    print("M3 experiments completed")
    print("Results saved to:", RESULT_DIR)

finally:

    client.close()


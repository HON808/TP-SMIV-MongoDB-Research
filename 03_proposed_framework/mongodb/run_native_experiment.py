import json
import copy
import csv
import time
import statistics
import math

from datetime import datetime
from pathlib import Path
from collections import Counter

from pymongo import MongoClient, ASCENDING
from pymongo.errors import WriteError, DuplicateKeyError

from native_validator import build_native_validator


ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = ROOT / "02_datasets" / "synthetic"

RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S_%f")

RESULT_DIR = (
    ROOT / "05_results" / "reproduction_runs" /
    "native_mongodb" / RUN_ID
)

RESULT_DIR.mkdir(parents=True, exist_ok=False)

REPETITIONS = 5

DATABASE_NAME = "tp_smiv_research"

client = MongoClient(
    "mongodb://127.0.0.1:27017",
    serverSelectionTimeoutMS=5000
)

client.admin.command("ping")

db = client[DATABASE_NAME]


def load_json(filename):

    with open(
        DATA_DIR / filename,
        encoding="utf-8-sig"
    ) as f:

        return json.load(f)


clean_data = load_json("clean_1000.json")

corrupted_data = load_json("corrupted_1000.json")

ground_truth = load_json("ground_truth_1000.json")

truth_map = {
    item["record_index"]: item
    for item in ground_truth
}

assert len(clean_data) == len(corrupted_data) == 1000
assert len(truth_map) == len(ground_truth) == 100
assert all(0 <= i < len(clean_data) for i in truth_map)

modified_indices = set(truth_map)

normal_indices = [
    i for i in range(len(clean_data))
    if i not in modified_indices
]

insertion_order = (
    normal_indices + sorted(modified_indices)
)

all_results = []
all_rule_results = []


def safe_divide(a, b):

    return a / b if b else None


def percentile95(values):

    ordered = sorted(values)

    index = math.ceil(0.95 * len(ordered)) - 1

    return ordered[index]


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


def run_experiment(dataset_name, dataset, run):

    collection_name = (
        f"native_{dataset_name}_{RUN_ID}_r{run}"
    )

    collection = create_collection(collection_name)

    latencies = []
    raw_results = []

    tp = fp = tn = fn = 0

    rule_total = Counter()
    rule_detected = Counter()

    batch_start = time.perf_counter()

    for index in insertion_order:

        document = copy.deepcopy(dataset[index])

        expected_invalid = (
            dataset_name == "corrupted"
            and index in truth_map
        )

        rule_id = (
            truth_map[index]["rule_id"]
            if expected_invalid
            else None
        )

        start = time.perf_counter()

        try:

            collection.insert_one(document)

            accepted = True
            error_code = None

        except DuplicateKeyError as e:

            accepted = False
            error_code = e.code

        except WriteError as e:

            if e.code != 121:
                raise

            accepted = False
            error_code = e.code

        end = time.perf_counter()

        latency = (end - start) * 1000

        latencies.append(latency)

        rejected = not accepted

        if expected_invalid:

            rule_total[rule_id] += 1

            if rejected:

                tp += 1

                rule_detected[rule_id] += 1

            else:

                fn += 1

        else:

            if rejected:
                fp += 1
            else:
                tn += 1

        raw_results.append({
            "record_index": index,
            "studentId": document["studentId"],
            "expected_invalid": expected_invalid,
            "injected_rule": rule_id,
            "accepted": accepted,
            "error_code": error_code,
            "latency_ms": latency
        })

    batch_end = time.perf_counter()

    total_time = (batch_end - batch_start) * 1000

    precision = safe_divide(tp, tp + fp)

    recall = safe_divide(tp, tp + fn)

    f1 = safe_divide(
        2 * tp,
        2 * tp + fp + fn
    )

    accuracy = (tp + tn) / len(dataset)

    stored_records = collection.count_documents({})

    result = {
        "dataset": dataset_name,
        "run": run,
        "submitted": len(dataset),
        "accepted": tn + fn,
        "rejected": tp + fp,
        "stored_records": stored_records,
        "TP": tp,
        "FP": fp,
        "TN": tn,
        "FN": fn,
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "accuracy": accuracy,
        "mean_latency_ms": statistics.mean(latencies),
        "std_latency_ms": statistics.stdev(latencies),
        "p95_latency_ms": percentile95(latencies),
        "total_time_ms": total_time,
        "throughput_records_sec": (
            len(dataset) / (total_time / 1000)
        )
    }

    rule_results = []

    for rule in sorted(rule_total):

        rule_results.append({
            "dataset": dataset_name,
            "run": run,
            "rule_id": rule,
            "injected": rule_total[rule],
            "rejected": rule_detected[rule],
            "missed": (
                rule_total[rule] - rule_detected[rule]
            ),
            "detection_rate": (
                rule_detected[rule] / rule_total[rule]
            )
        })

    output = RESULT_DIR / (
        f"{dataset_name}_run_{run}.json"
    )

    with open(output, "w", encoding="utf-8") as f:

        json.dump({
            "summary": result,
            "rule_results": rule_results,
            "records": raw_results
        }, f, indent=2, ensure_ascii=False)

    assert stored_records == result["accepted"]

    print("\nDataset:", dataset_name)
    print("Run:", run)
    print("Accepted:", result["accepted"])
    print("Rejected:", result["rejected"])
    print("TP:", tp, "FP:", fp, "TN:", tn, "FN:", fn)
    print("Precision:", precision)
    print("Recall:", recall)
    print("F1-score:", f1)

    print(
        "Mean latency:",
        round(result["mean_latency_ms"], 4),
        "ms"
    )

    print(
        "P95 latency:",
        round(result["p95_latency_ms"], 4),
        "ms"
    )

    print(
        "Throughput:",
        round(result["throughput_records_sec"], 2),
        "records/sec",
        flush=True
    )

    return result, rule_results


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


try:

    print("MongoDB Native Validation Experiment")
    print("Run ID:", RUN_ID)
    print("MongoDB version:", client.server_info()["version"])
    print("Repetitions:", REPETITIONS)
    print("Insertion order: unchanged records first")

    # Warm-up using a separate temporary collection

    warmup = create_collection(
        f"native_warmup_{RUN_ID}"
    )

    for document in clean_data[:50]:

        warmup.insert_one(copy.deepcopy(document))

    warmup.drop()

    print("Warm-up completed", flush=True)

    # Alternate dataset order between repetitions

    datasets = [
        ("clean", clean_data),
        ("corrupted", corrupted_data)
    ]

    for run in range(1, REPETITIONS + 1):

        order = (
            datasets
            if run % 2 == 1
            else list(reversed(datasets))
        )

        for dataset_name, dataset in order:

            result, rules = run_experiment(
                dataset_name,
                dataset,
                run
            )

            all_results.append(result)

            all_rule_results.extend(rules)

    save_csv("native_all_runs.csv", all_results)

    save_csv("native_rule_results.csv", all_rule_results)

    summaries = []

    metrics = [
        "accepted",
        "rejected",
        "TP",
        "FP",
        "TN",
        "FN",
        "precision",
        "recall",
        "f1_score",
        "accuracy",
        "mean_latency_ms",
        "p95_latency_ms",
        "total_time_ms",
        "throughput_records_sec"
    ]

    for dataset_name, _ in datasets:

        rows = [
            r for r in all_results
            if r["dataset"] == dataset_name
        ]

        summary = {
            "dataset": dataset_name,
            "repetitions": len(rows)
        }

        for metric in metrics:

            values = [
                r[metric]
                for r in rows
                if r[metric] is not None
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

    save_csv("native_summary.csv", summaries)

    print("\n" + "=" * 60)
    print("All MongoDB native experiments completed")
    print("Results saved to:", RESULT_DIR)

finally:

    client.close()


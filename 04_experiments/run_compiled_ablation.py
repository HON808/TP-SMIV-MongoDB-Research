import sys
import json
import csv
import math
import time
import random
import statistics
import tracemalloc

from pathlib import Path
from datetime import datetime
from collections import defaultdict
from copy import deepcopy

ROOT = Path(__file__).resolve().parents[1]

FRAMEWORK = ROOT / "03_proposed_framework"

sys.path.insert(0, str(FRAMEWORK))

from compiled_schema_validator import CompiledSchemaValidator
from incremental_validator import IncrementalValidator
from detector_optimized_validator import DetectorOptimizedValidator
from index_optimized_validator import IndexOptimizedValidator
from optimized_incremental_validator import OptimizedIncrementalValidator


REPETITIONS = 10
WARMUP = 100
SEED = 42

RUN_ID = datetime.now().strftime(
    "%Y%m%d_%H%M%S_%f"
)

OUTPUT = (
    ROOT / "05_results" / "reproduction_runs" / "ablation_compiled" / RUN_ID
)

OUTPUT.mkdir(parents=True, exist_ok=True)


# Reuse the existing workload preparation.
# Stop before the original benchmark begins.

source_file = FRAMEWORK / "test_update_equivalence.py"

source = source_file.read_text(
    encoding="utf-8-sig"
)

marker = "\nresults = []"

if marker not in source:
    raise RuntimeError(
        "Original workload boundary not found"
    )

preparation = source.split(marker, 1)[0]

namespace = {
    "__file__": str(source_file),
    "__name__": "workload_preparation"
}

exec(
    compile(preparation, str(source_file), "exec"),
    namespace
)

clean = namespace["clean"]
profiles = namespace["profiles"]
workload = namespace["workload"]
uniqueness_callback = namespace["uniqueness_callback"]

assert len(workload) == 1100

assert sum(
    item["expected_valid"] for item in workload
) == 1000

print("Workload prepared:", len(workload))


MODEL_CLASSES = {
    "M4": CompiledSchemaValidator,
    "M5": IncrementalValidator,
    "M5-A": DetectorOptimizedValidator,
    "M5-B": IndexOptimizedValidator,
    "M5-OPT": OptimizedIncrementalValidator
}

MODEL_NAMES = list(MODEL_CLASSES)


def percentile(values, p):

    ordered = sorted(values)

    return ordered[
        math.ceil(p * len(ordered)) - 1
    ]


def execute(model_name, model, item):

    index = item["record_index"]

    profile_id = profiles[index]

    old = clean[index]

    new = item["new_document"]

    callback = uniqueness_callback(index)

    start = time.perf_counter_ns()

    if model_name == "M4":

        report = model.validate(
            new,
            callback,
            profile_id
        )

        mode = "full"

    else:

        result = model.validate_update(
            old,
            new,
            callback,
            profile_id=profile_id,
            old_profile_id=profile_id,
            old_validated=True,
            policy_unchanged=True
        )

        report = result["report"]

        mode = result["mode"]

    elapsed = (
        time.perf_counter_ns() - start
    ) / 1_000_000

    violations = [
        v.to_dict()
        for v in report.violations
    ]

    return {
        "valid": report.valid,
        "violations": violations,
        "rules_executed": len(report.executed_rules),
        "executed_rules": list(report.executed_rules),
        "latency_ms": elapsed,
        "mode": mode
    }


# Independent correctness reference.
# Reference calculations are excluded from timing.

reference_model = CompiledSchemaValidator()

reference = []

for item in workload:

    result = execute(
        "M4",
        reference_model,
        item
    )

    detected = {
        v["rule_id"]
        for v in result["violations"]
    }

    if result["valid"] != item["expected_valid"]:
        raise RuntimeError(
            "M4 ground-truth mismatch"
        )

    expected_rule = item["expected_rule"]

    if (
        expected_rule is not None
        and expected_rule not in detected
    ):
        raise RuntimeError(
            "M4 expected rule not detected"
        )

    reference.append(result)

print("Ground truth verified")


# Initialization and memory measurements.
# Memory profiling is separate from runtime tests.

initialization = []

for name, cls in MODEL_CLASSES.items():

    for repetition in range(REPETITIONS):

        start = time.perf_counter_ns()

        instance = cls()

        elapsed = (
            time.perf_counter_ns() - start
        ) / 1_000_000

        del instance

        initialization.append({
            "model": name,
            "repetition": repetition + 1,
            "initialization_ms": elapsed
        })


memory_results = []

for name, cls in MODEL_CLASSES.items():

    tracemalloc.start()

    instance = cls()

    current, peak = (
        tracemalloc.get_traced_memory()
    )

    tracemalloc.stop()

    memory_results.append({
        "model": name,
        "retained_python_bytes": current,
        "peak_python_bytes": peak
    })

    del instance


# Main controlled benchmark.

raw = []
run_summaries = []
errors = []


for repetition in range(REPETITIONS):

    print("\n" + "=" * 60)

    print(
        "Repetition:",
        repetition + 1,
        "/",
        REPETITIONS
    )

    offset = repetition % len(MODEL_NAMES)

    order = (
        MODEL_NAMES[offset:]
        + MODEL_NAMES[:offset]
    )

    positions = list(range(len(workload)))

    random.Random(
        SEED + repetition
    ).shuffle(positions)

    print("Model order:", order)

    for name in order:

        model = MODEL_CLASSES[name]()

        # Every model receives the same warm-up
        # operations within this repetition.

        for position in positions[:WARMUP]:

            execute(
                name,
                model,
                workload[position]
            )

        rows = []

        for position in positions:

            item = workload[position]

            result = execute(
                name,
                model,
                item
            )

            expected = reference[position]

            detected = {
                v["rule_id"]
                for v in result["violations"]
            }

            equivalent = (
                result["valid"] == expected["valid"]
                and result["violations"]
                == expected["violations"]
            )

            correct = (
                equivalent
                and result["valid"]
                == item["expected_valid"]
                and (
                    item["expected_rule"] is None
                    or item["expected_rule"] in detected
                )
            )

            same_incremental_rules = True

            if name != "M4":

                # All incremental variants must
                # match the original M5 selection.

                baseline_key = (
                    repetition + 1,
                    position
                )

            row = {
                "repetition": repetition + 1,
                "model": name,
                "workload_position": position,
                "record_index": item["record_index"],
                "profile_id": profiles[
                    item["record_index"]
                ],
                "group": item["group"],
                "operation": item["operation"],
                "expected_valid": item["expected_valid"],
                "expected_rule": item["expected_rule"],
                "actual_valid": result["valid"],
                "equivalent": equivalent,
                "correct": correct,
                "rules_executed":
                    result["rules_executed"],
                "executed_rules":
                    result["executed_rules"],
                "latency_ms":
                    result["latency_ms"],
                "mode": result["mode"]
            }

            rows.append(row)

            if not correct:

                errors.append({
                    **row,
                    "actual_violations":
                        result["violations"],
                    "reference_violations":
                        expected["violations"]
                })

        raw.extend(rows)

        times = [
            r["latency_ms"]
            for r in rows
        ]

        total_ms = sum(times)

        tp = sum(
            not r["expected_valid"]
            and not r["actual_valid"]
            for r in rows
        )

        tn = sum(
            r["expected_valid"]
            and r["actual_valid"]
            for r in rows
        )

        fp = sum(
            r["expected_valid"]
            and not r["actual_valid"]
            for r in rows
        )

        fn = sum(
            not r["expected_valid"]
            and r["actual_valid"]
            for r in rows
        )

        summary = {
            "repetition": repetition + 1,
            "model": name,
            "operations": len(rows),
            "correct": sum(
                r["correct"] for r in rows
            ),
            "equivalent": sum(
                r["equivalent"] for r in rows
            ),
            "TP": tp,
            "TN": tn,
            "FP": fp,
            "FN": fn,
            "accuracy": (tp + tn) / len(rows),
            "rules_executed": sum(
                r["rules_executed"] for r in rows
            ),
            "mean_latency_ms":
                statistics.mean(times),
            "median_latency_ms":
                statistics.median(times),
            "p95_latency_ms":
                percentile(times, 0.95),
            "operation_latency_sd_ms":
                statistics.stdev(times),
            "validation_rate_ops_sec":
                len(rows) * 1000 / total_ms,
            "fallback_count": sum(
                r["mode"] == "full_fallback"
                for r in rows
            )
        }

        run_summaries.append(summary)

        print(
            name,
            "| Correct:",
            summary["correct"],
            "/",
            len(rows),
            "| Mean:",
            round(summary["mean_latency_ms"], 6),
            "ms",
            "| P95:",
            round(summary["p95_latency_ms"], 6),
            "ms",
            "| Rules:",
            summary["rules_executed"]
        )


# Verify identical rule selection across
# all incremental variants.

selection_reference = {
    (
        r["repetition"],
        r["workload_position"]
    ): r["executed_rules"]
    for r in raw
    if r["model"] == "M5"
}

selection_errors = []

for row in raw:

    if row["model"] in (
        "M5-A", "M5-B", "M5-OPT"
    ):

        key = (
            row["repetition"],
            row["workload_position"]
        )

        if (
            row["executed_rules"]
            != selection_reference[key]
        ):

            selection_errors.append(row)


# Aggregate results across repetitions.

aggregate = []

baseline_rules = statistics.mean(
    r["rules_executed"]
    for r in run_summaries
    if r["model"] == "M4"
)

baseline_latency = statistics.mean(
    r["mean_latency_ms"]
    for r in run_summaries
    if r["model"] == "M4"
)

original_m5_latency = statistics.mean(
    r["mean_latency_ms"]
    for r in run_summaries
    if r["model"] == "M5"
)


for name in MODEL_NAMES:

    rows = [
        r for r in run_summaries
        if r["model"] == name
    ]

    means = [
        r["mean_latency_ms"]
        for r in rows
    ]

    mean_latency = statistics.mean(means)

    mean_rules = statistics.mean(
        r["rules_executed"]
        for r in rows
    )

    tp = sum(r["TP"] for r in rows)
    tn = sum(r["TN"] for r in rows)
    fp = sum(r["FP"] for r in rows)
    fn = sum(r["FN"] for r in rows)

    precision = tp / (tp + fp) if tp + fp else None

    recall = tp / (tp + fn) if tp + fn else None

    f1 = (
        2 * tp / (2 * tp + fp + fn)
        if 2 * tp + fp + fn
        else None
    )

    aggregate.append({
        "model": name,
        "repetitions": len(rows),
        "total_operations": sum(
            r["operations"] for r in rows
        ),
        "correct_operations": sum(
            r["correct"] for r in rows
        ),
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "accuracy":
            (tp + tn) / (tp + tn + fp + fn),
        "precision": precision,
        "recall": recall,
        "f1_score": f1,
        "mean_latency_ms": mean_latency,
        "between_run_sd_ms":
            statistics.stdev(means),
        "mean_median_latency_ms":
            statistics.mean(
                r["median_latency_ms"]
                for r in rows
            ),
        "mean_p95_latency_ms":
            statistics.mean(
                r["p95_latency_ms"]
                for r in rows
            ),
        "mean_validation_rate_ops_sec":
            statistics.mean(
                r["validation_rate_ops_sec"]
                for r in rows
            ),
        "mean_rules_per_run": mean_rules,
        "rule_reduction_vs_m4_percent":
            (1 - mean_rules / baseline_rules) * 100,
        "latency_reduction_vs_m4_percent":
            (1 - mean_latency / baseline_latency) * 100,
        "latency_reduction_vs_m5_percent":
            (1 - mean_latency / original_m5_latency) * 100,
        "mean_initialization_ms":
            statistics.mean(
                r["initialization_ms"]
                for r in initialization
                if r["model"] == name
            ),
        "fallback_count": sum(
            r["fallback_count"] for r in rows
        )
    })


def save_json(filename, data):

    with open(
        OUTPUT / filename,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=2,
            ensure_ascii=False
        )


def save_csv(filename, rows):

    if not rows:
        return

    with open(
        OUTPUT / filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0])
        )

        writer.writeheader()

        writer.writerows(rows)


save_json("raw_operations.json", raw)

save_json("correctness_errors.json", errors)

save_json(
    "rule_selection_errors.json",
    selection_errors
)

save_json("aggregate_summary.json", aggregate)

save_csv("aggregate_summary.csv", aggregate)

save_csv("per_run_summary.csv", run_summaries)

save_csv("initialization.csv", initialization)

save_csv("initialization_memory.csv", memory_results)

save_json("experiment_config.json", {
    "seed": SEED,
    "repetitions": REPETITIONS,
    "warmup_per_model_per_run": WARMUP,
    "operations_per_model_per_run": len(workload),
    "models": MODEL_NAMES,
    "total_measured_operations": len(raw),
    "timing": "external perf_counter_ns",
    "workload": "fixed snapshot update validation",
    "database_io_included": False,
    "correctness_errors": len(errors),
    "rule_selection_errors": len(selection_errors)
})


print("\n" + "=" * 70)

print("FINAL ABLATION SUMMARY")

for row in aggregate:

    print(
        row["model"],
        "| Mean:",
        round(row["mean_latency_ms"], 6),
        "| SD:",
        round(row["between_run_sd_ms"], 6),
        "| P95:",
        round(row["mean_p95_latency_ms"], 6),
        "| Rules:",
        row["mean_rules_per_run"],
        "| Accuracy:",
        row["accuracy"]
    )

print("\nMeasured operations:", len(raw))

print("Correctness errors:", len(errors))

print(
    "Rule selection errors:",
    len(selection_errors)
)

print("Results saved:", OUTPUT)

assert len(raw) == (
    len(MODEL_NAMES)
    * REPETITIONS
    * len(workload)
)

if errors or selection_errors:

    raise SystemExit(1)

print("Controlled ablation experiment completed")



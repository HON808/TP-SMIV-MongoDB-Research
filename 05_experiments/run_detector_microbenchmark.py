import csv
import json
import random
import statistics
import sys
import time

from copy import deepcopy
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0, str(ROOT / "03_proposed_framework")
)

from change_detector import (
    detect_changed_paths as original_detector
)

from optimized_change_detector import (
    detect_changed_paths as optimized_detector
)

DETECTORS = {
    "Original": original_detector,
    "Optimized": optimized_detector
}

LENGTHS = [10, 50, 100, 250, 500, 1000]
POSITIONS = ["first", "middle", "last", "unchanged"]

REPETITIONS = 5
OPERATIONS = 1000
WARMUP = 100
SEED = 42

OUTPUT = (
    ROOT / "06_results" / "array_detector_microbenchmark"
    / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
)

OUTPUT.mkdir(parents=True, exist_ok=False)

raw = []
errors = []
summary = []

for length in LENGTHS:

    old = {
        "courses": {
            "Test": {
                "scores": [80] * length
            }
        }
    }

    cases = {}

    for position in POSITIONS:

        new = deepcopy(old)

        indices = {
            "first": 0,
            "middle": length // 2,
            "last": length - 1
        }

        if position != "unchanged":

            new["courses"]["Test"]["scores"][
                indices[position]
            ] = 81

        expected = (
            set()
            if position == "unchanged"
            else {"courses.Test.scores"}
        )

        cases[position] = (new, expected)

    for repetition in range(REPETITIONS):

        conditions = [
            (position, detector)
            for position in POSITIONS
            for detector in DETECTORS
        ]

        rng = random.Random(
            SEED + length + repetition
        )

        rng.shuffle(conditions)

        for position, detector_name in conditions:

            detector = DETECTORS[detector_name]

            new, expected = cases[position]

            for _ in range(WARMUP):
                detector(old, new)

            times = []

            for operation in range(OPERATIONS):

                start = time.perf_counter_ns()

                result = detector(old, new)

                elapsed_us = (
                    time.perf_counter_ns() - start
                ) / 1000

                correct = result == expected

                row = {
                    "array_length": length,
                    "position": position,
                    "detector": detector_name,
                    "repetition": repetition + 1,
                    "operation": operation + 1,
                    "latency_us": elapsed_us,
                    "correct": correct
                }

                raw.append(row)
                times.append(elapsed_us)

                if not correct:
                    errors.append(row)

            summary.append({
                "array_length": length,
                "position": position,
                "detector": detector_name,
                "repetition": repetition + 1,
                "mean_us": statistics.mean(times),
                "median_us": statistics.median(times)
            })

    print("Completed array length:", length)


def save_csv(name, rows):

    with open(
        OUTPUT / name,
        "w",
        newline="",
        encoding="utf-8"
    ) as f:

        writer = csv.DictWriter(
            f, fieldnames=list(rows[0])
        )

        writer.writeheader()
        writer.writerows(rows)


aggregate = []

print("\nFINAL DETECTOR SUMMARY")

for length in LENGTHS:

    for position in POSITIONS:

        for detector_name in DETECTORS:

            rows = [
                row for row in summary
                if row["array_length"] == length
                and row["position"] == position
                and row["detector"] == detector_name
            ]

            means = [
                row["mean_us"] for row in rows
            ]

            result = {
                "array_length": length,
                "position": position,
                "detector": detector_name,
                "mean_us": statistics.mean(means),
                "sd_run_mean_us": statistics.stdev(means),
                "mean_median_us": statistics.mean(
                    row["median_us"] for row in rows
                )
            }

            aggregate.append(result)

            print(
                length,
                "|", position,
                "|", detector_name,
                "| Mean:",
                round(result["mean_us"], 4),
                "us"
            )

save_csv("raw_operations.csv", raw)
save_csv("per_run_summary.csv", summary)
save_csv("aggregate_summary.csv", aggregate)

(OUTPUT / "correctness_errors.json").write_text(
    json.dumps(errors, indent=2),
    encoding="utf-8"
)

(OUTPUT / "experiment_config.json").write_text(
    json.dumps({
        "lengths": LENGTHS,
        "positions": POSITIONS,
        "detectors": list(DETECTORS),
        "repetitions": REPETITIONS,
        "operations_per_run": OPERATIONS,
        "warmup_per_run": WARMUP,
        "seed": SEED,
        "measured_operations": len(raw),
        "scope": "Isolated change detection",
        "database_io": False,
        "unit": "microseconds"
    }, indent=2),
    encoding="utf-8"
)

print("\nMeasured operations:", len(raw))
print("Expected operations:", 240000)
print("Correctness errors:", len(errors))
print("Results saved:", OUTPUT)

if len(raw) != 240000 or errors:
    raise SystemExit(1)

print("Detector microbenchmark completed successfully")

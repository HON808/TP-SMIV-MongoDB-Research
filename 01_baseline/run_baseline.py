import json
import sys
import time
import statistics
import csv
from pathlib import Path

# Repository paths
ROOT = Path(__file__).resolve().parents[1]

JSONCURER_ROOT = ROOT / "01_baseline" / "JsonCurer"
DATA_DIR = ROOT / "02_datasets" / "synthetic"
from datetime import datetime

RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
RESULT_DIR = ROOT / "05_results" / "reproduction_runs" / "baseline_reproduction" / RUN_ID

RESULT_DIR.mkdir(parents=True, exist_ok=True)

sys.path.insert(
    0,
    str(JSONCURER_ROOT / "backend" / "src")
)

# Original JsonCurer algorithms
from schemaSimGen import aggregated_schema
from issueCheck import issueList

# Experimental configuration
DICT_SIM = 0.5
ARRAY_SIM = 0.5
REPETITIONS = 5

DATASETS = [
    "clean_1000.json",
    "corrupted_1000.json"
]

all_results = []
summary_results = []

for filename in DATASETS:

    print("\n" + "=" * 60)
    print("Dataset:", filename)

    dataset_results = []

    for run in range(1, REPETITIONS + 1):

        print(
            f"Running experiment {run}/{REPETITIONS}",
            flush=True
        )

        # Reload fresh data for every repetition
        with open(
            DATA_DIR / filename,
            "r",
            encoding="utf-8-sig"
        ) as f:
            data = json.load(f)

        record_count = len(data)

        # Schema generation
        start = time.perf_counter()

        _, vis_tree = aggregated_schema(
            data,
            dict_sim=DICT_SIM,
            arr_sim=ARRAY_SIM
        )

        schema_end = time.perf_counter()

        # Issue detection
        issues = issueList(vis_tree, data)

        end = time.perf_counter()

        result = {
            "dataset": filename,
            "run": run,
            "records": record_count,
            "dict_similarity": DICT_SIM,
            "array_similarity": ARRAY_SIM,
            "schema_time_ms": (schema_end - start) * 1000,
            "detection_time_ms": (end - schema_end) * 1000,
            "total_time_ms": (end - start) * 1000
        }

        dataset_results.append(result)
        all_results.append(result)

        raw_result = {
            **result,
            "issues": issues
        }

        output = RESULT_DIR / (
            f"{Path(filename).stem}_run_{run}.json"
        )

        with open(output, "w", encoding="utf-8") as f:
            json.dump(
                raw_result,
                f,
                indent=2,
                ensure_ascii=False
            )

        print(
            "Total time:",
            round(result["total_time_ms"], 2),
            "ms",
            flush=True
        )

    # Calculate descriptive statistics
    summary = {
        "dataset": filename,
        "records": record_count,
        "repetitions": REPETITIONS
    }

    metrics = [
        "schema_time_ms",
        "detection_time_ms",
        "total_time_ms"
    ]

    for metric in metrics:

        values = [
            result[metric]
            for result in dataset_results
        ]

        summary[f"mean_{metric}"] = statistics.mean(values)

        summary[f"std_{metric}"] = statistics.stdev(values)

    summary_results.append(summary)

# Save all individual experiment timings
with open(
    RESULT_DIR / "baseline_all_runs.csv",
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=list(all_results[0].keys())
    )

    writer.writeheader()
    writer.writerows(all_results)

# Save summary statistics
with open(
    RESULT_DIR / "baseline_summary.csv",
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=list(summary_results[0].keys())
    )

    writer.writeheader()
    writer.writerows(summary_results)

print("\n" + "=" * 60)
print("All baseline experiments completed.")
print("Results saved to:", RESULT_DIR)

for summary in summary_results:

    print("\nDataset:", summary["dataset"])

    print(
        "Mean total time:",
        round(summary["mean_total_time_ms"], 2),
        "ms"
    )

    print(
        "Standard deviation:",
        round(summary["std_total_time_ms"], 2),
        "ms"
    )

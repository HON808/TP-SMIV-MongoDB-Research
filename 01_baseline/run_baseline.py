import json
import sys
import time
from pathlib import Path

print("Starting JsonCurer baseline experiment...", flush=True)

ROOT = Path(__file__).resolve().parent

sys.path.insert(0, str(ROOT / "backend" / "src"))

from schemaSimGen import aggregated_schema
from issueCheck import issueList

DATA_DIR = ROOT / "research_data" / "synthetic_data"
RESULT_DIR = ROOT / "research_results" / "baseline"

RESULT_DIR.mkdir(parents=True, exist_ok=True)

datasets = [
    "clean_1000.json",
    "corrupted_1000.json"
]

for filename in datasets:

    print("\n" + "=" * 50)
    print("Dataset:", filename)

    path = DATA_DIR / filename

    with open(path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)

    record_count = len(data)
    print("Records:", record_count)

    print("Generating aggregated schema...")

    start = time.perf_counter()

    _, vis_tree = aggregated_schema(
        data,
        dict_sim=0.5,
        arr_sim=0.5
    )

    schema_end = time.perf_counter()

    print("Detecting data quality issues...")

    issues = issueList(vis_tree, data)

    end = time.perf_counter()

    result = {
        "dataset": filename,
        "records": record_count,
        "dict_similarity": 0.5,
        "array_similarity": 0.5,
        "schema_time_ms": (schema_end - start) * 1000,
        "detection_time_ms": (end - schema_end) * 1000,
        "total_time_ms": (end - start) * 1000,
        "issues": issues
    }

    output = RESULT_DIR / (
        Path(filename).stem + "_results.json"
    )

    with open(output, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print("Schema time (ms):",
          round(result["schema_time_ms"], 2))

    print("Detection time (ms):",
          round(result["detection_time_ms"], 2))

    print("Total time (ms):",
          round(result["total_time_ms"], 2))

    print("Results saved:", output)

print("\nBaseline experiments completed.")

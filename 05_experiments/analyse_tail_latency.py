import json
import math
import csv
import statistics

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUN = (
    ROOT / "06_results"
    / "mongodb_end_to_end"
    / "20261210_173734_321312"
)

rows = json.loads(
    (RUN / "raw_operations.json").read_text(
        encoding="utf-8-sig"
    )
)

assert len(rows) == 38500

MODELS = [
    "M2-H", "M3-H", "M4",
    "M5", "M5-A", "M5-B", "M5-OPT"
]

STAGES = [
    "read",
    "trust_verification",
    "validation",
    "token_issuance",
    "database_write"
]


def percentile(values, p):

    values = sorted(values)

    return values[
        math.ceil(len(values) * p) - 1
    ]


summary = []
top_operations = []

for model in MODELS:

    selected = [
        r for r in rows
        if r["model"] == model
    ]

    times = [
        r["external_latency_ms"]
        for r in selected
    ]

    median = statistics.median(times)

    result = {
        "model": model,
        "operations": len(times),
        "mean_ms": statistics.mean(times),
        "median_ms": median,
        "p95_ms": percentile(times, 0.95),
        "p99_ms": percentile(times, 0.99),
        "p999_ms": percentile(times, 0.999),
        "maximum_ms": max(times),
        "above_10ms": sum(t > 10 for t in times),
        "above_50ms": sum(t > 50 for t in times),
        "above_100ms": sum(t > 100 for t in times),
        "above_1000ms": sum(t > 1000 for t in times)
    }

    summary.append(result)

    print("\nMODEL:", model)

    for key, value in result.items():

        if key != "model":

            print(
                key,
                round(value, 6)
                if isinstance(value, float)
                else value
            )

    slowest = sorted(
        selected,
        key=lambda r: r["external_latency_ms"],
        reverse=True
    )[:10]

    for row in slowest:

        timing = row["timing_ms"]

        dominant = max(
            STAGES,
            key=lambda stage: timing.get(stage, 0)
        )

        top_operations.append({
            "model": model,
            "repetition": row["repetition"],
            "position": row["position"],
            "record_index": row["record_index"],
            "group": row["group"],
            "operation": row["operation"],
            "external_latency_ms":
                row["external_latency_ms"],
            "dominant_stage": dominant,
            "dominant_stage_ms":
                timing.get(dominant, 0),
            "timing_ms": timing
        })


def save_json(name, data):

    (RUN / name).write_text(
        json.dumps(data, indent=2),
        encoding="utf-8"
    )


save_json(
    "tail_latency_summary.json",
    summary
)

save_json(
    "slowest_operations.json",
    top_operations
)

with open(
    RUN / "tail_latency_summary.csv",
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=list(summary[0])
    )

    writer.writeheader()
    writer.writerows(summary)

print("\n" + "=" * 60)
print("TOP 10 SLOWEST OPERATIONS OVERALL")

for row in sorted(
    top_operations,
    key=lambda r: r["external_latency_ms"],
    reverse=True
)[:10]:

    print(
        row["model"],
        "| Run:", row["repetition"],
        "| Latency:",
        round(row["external_latency_ms"], 4),
        "| Stage:", row["dominant_stage"],
        "| Stage latency:",
        round(row["dominant_stage_ms"], 4)
    )

print("\nAnalysed operations:", len(rows))
print("Results saved:", RUN)
print("Tail latency analysis completed")

import csv
import json
import math
import random
import statistics
import sys
import time

from pathlib import Path
from copy import deepcopy
from datetime import datetime
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0, str(ROOT / "03_proposed_framework")
)

from compiled_schema_validator import CompiledSchemaValidator
from incremental_validator import IncrementalValidator
from index_optimized_validator import IndexOptimizedValidator
from optimized_incremental_validator import OptimizedIncrementalValidator

DATA = ROOT / "02_datasets" / "heterogeneous"

OUTPUT = (
    ROOT / "06_results" / "array_position_sensitivity"
    / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
)

OUTPUT.mkdir(parents=True, exist_ok=False)

SEED = 42
FACTORS = [1, 10, 50]
REPETITIONS = 5
WARMUP = 20

POSITIONS = ["first", "middle", "last"]

SCENARIOS = [
    f"{scenario}_{position}"
    for scenario in ["U3_course_name", "U4_score"]
    for position in POSITIONS
]

MODELS = {
    "M4": CompiledSchemaValidator(),
    "M5": IncrementalValidator(),
    "M5-B": IndexOptimizedValidator(),
    "M5-OPT": OptimizedIncrementalValidator()
}


def load(name):
    return json.loads(
        (DATA / name).read_text(encoding="utf-8-sig")
    )


clean = load("clean_heterogeneous_1000.json")
manifest = load("profile_manifest_1000.json")

profiles = {
    item["record_index"]: item["profile_id"]
    for item in manifest
}

owners = {
    doc["studentId"]: i
    for i, doc in enumerate(clean)
}

assert len(owners) == len(clean) == 1000

rng = random.Random(SEED)

samples = {}

for profile_id in ["P01", "P02", "P03"]:

    candidates = [
        i for i in range(len(clean))
        if profiles[i] == profile_id
    ]

    samples[profile_id] = rng.sample(
        candidates, 60
    )


def uniqueness_callback(index):

    def id_exists(student_id):

        return (
            student_id in owners
            and owners[student_id] != index
        )

    return id_exists


def recalculate(document):

    weighted_total = 0
    total_credits = 0

    for section in document["courses"].values():

        credits = sum(section["credits"])

        weighted = sum(
            score * credit
            for score, credit in zip(
                section["scores"],
                section["credits"]
            )
        )

        section["secScore"] = weighted / credits

        weighted_total += weighted
        total_credits += credits

    document["overall_points"]["w_avg"] = (
        weighted_total / total_credits
    )


def expand_document(document, factor):

    expanded = deepcopy(document)

    if factor == 1:
        return expanded

    for section in expanded["courses"].values():

        original_names = section["courseNames"]

        section["scores"] = (
            section["scores"] * factor
        )

        section["credits"] = (
            section["credits"] * factor
        )

        section["courseNames"] = [
            f"{name} [Block {block + 1}]"
            for block in range(factor)
            for name in original_names
        ]

    recalculate(expanded)

    return expanded


def get_position(length, position):

    if position == "first":
        return 0

    if position == "middle":
        return length // 2

    if position == "last":
        return length - 1

    raise ValueError(position)


def make_update(old, scenario, index):

    new = deepcopy(old)

    base_scenario, position = scenario.rsplit("_", 1)

    category = next(iter(new["courses"]))
    section = new["courses"][category]

    if base_scenario == "U3_course_name":

        array = section["courseNames"]

        selected_index = get_position(
            len(array), position
        )

        array[selected_index] += " Updated"

    elif base_scenario == "U4_score":

        array = section["scores"]

        selected_index = get_position(
            len(array), position
        )

        score = array[selected_index]

        array[selected_index] = (
            score + 1 if score < 100 else score - 1
        )

        recalculate(new)

    else:
        raise ValueError(scenario)

    assert old != new

    return new


def selected_indices(scenario):

    if scenario == "U2_club":

        return (
            samples["P01"][:60]
            + samples["P03"][:60]
        )

    return (
        samples["P01"][:40]
        + samples["P02"][:40]
        + samples["P03"][:40]
    )


def expected_rules(profile_id, scenario):

    scenario = scenario.rsplit("_", 1)[0]

    applicable = list(
        MODELS["M4"].loader.get_plan(
            profile_id
        )["applicable_rules"]
    )

    if scenario == "U5_broad":
        return applicable

    selected = {
        "U1_metadata": {"R05"},
        "U2_club": {"R02", "R05", "R10"},
        "U3_course_name": {"R05", "R07"},
        "U4_score": {
            "R01", "R03", "R04", "R05", "R07"
        }
    }[scenario]

    return [
        rule for rule in applicable
        if rule in selected
    ]


def invoke(model_name, item):

    model = MODELS[model_name]

    if model_name == "M4":

        report = model.validate(
            item["new"],
            item["callback"],
            item["profile"]
        )

        return report, "full"

    result = model.validate_update(
        item["old"],
        item["new"],
        item["callback"],
        profile_id=item["profile"],
        old_profile_id=item["profile"],
        old_validated=True,
        policy_unchanged=True
    )

    return result["report"], result["mode"]


def percentile(values, p):

    ordered = sorted(values)

    return ordered[
        math.ceil(len(ordered) * p) - 1
    ]


def save_json(name, value):

    (OUTPUT / name).write_text(
        json.dumps(value, indent=2),
        encoding="utf-8"
    )


def save_csv(name, rows):

    if not rows:
        return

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


raw = []
errors = []
dataset_statistics = []

model_names = list(MODELS)

print("Output:", OUTPUT)
print("Models:", model_names)
print("Complexity factors:", FACTORS)
print("Expected measured operations:", 43200)


for factor in FACTORS:

    print("\n" + "=" * 65)
    print("COMPLEXITY FACTOR:", factor)

    expanded = {}

    all_indices = sorted({
        i
        for indices in samples.values()
        for i in indices
    })

    for index in all_indices:

        document = expand_document(
            clean[index], factor
        )

        callback = uniqueness_callback(index)

        report = MODELS["M4"].validate(
            document,
            callback,
            profiles[index]
        )

        if not report.valid:

            raise ValueError(
                f"Invalid expanded document: "
                f"{factor}, {index}"
            )

        expanded[index] = document

        dataset_statistics.append({
            "factor": factor,
            "record_index": index,
            "profile_id": profiles[index],
            "course_entries": sum(
                len(s["scores"])
                for s in document["courses"].values()
            ),
            "json_bytes": len(
                json.dumps(
                    document,
                    ensure_ascii=False,
                    separators=(",", ":")
                ).encode("utf-8")
            )
        })

    print(
        "Verified expanded documents:",
        len(expanded)
    )

    for scenario_number, scenario in enumerate(
        SCENARIOS
    ):

        workload = []

        for index in selected_indices(scenario):

            old = expanded[index]

            new = make_update(
                old, scenario, index
            )

            callback = uniqueness_callback(index)

            reference = MODELS["M4"].validate(
                new,
                callback,
                profiles[index]
            )

            if not reference.valid:

                raise ValueError(
                    f"Invalid generated update: "
                    f"{factor}, {scenario}, {index}"
                )

            workload.append({
                "record_index": index,
                "profile": profiles[index],
                "old": old,
                "new": new,
                "array_length": len(
                    next(iter(old["courses"].values()))[
                        "courseNames"
                        if scenario.startswith("U3")
                        else "scores"
                    ]
                ),
                "callback": callback,
                "full_rules": len(
                    reference.executed_rules
                ),
                "expected_rules": expected_rules(
                    profiles[index], scenario
                )
            })

        assert len(workload) == 120

        for repetition in range(REPETITIONS):

            order = list(range(len(workload)))

            run_rng = random.Random(
                SEED + repetition
                + (scenario_number // 3) * 100
            )

            run_rng.shuffle(order)

            rotation = (
                repetition + scenario_number
                + FACTORS.index(factor)
            ) % len(model_names)

            execution_order = (
                model_names[rotation:]
                + model_names[:rotation]
            )

            for model_name in execution_order:

                for position in order[:WARMUP]:

                    invoke(
                        model_name,
                        workload[position]
                    )

                measured = []

                for position in order:

                    item = workload[position]

                    start = time.perf_counter_ns()

                    report, mode = invoke(
                        model_name, item
                    )

                    latency_ms = (
                        time.perf_counter_ns() - start
                    ) / 1_000_000

                    expected = (
                        list(
                            MODELS["M4"].loader.get_plan(
                                item["profile"]
                            )["applicable_rules"]
                        )
                        if model_name == "M4"
                        else item["expected_rules"]
                    )

                    correct = (
                        report.valid
                        and not report.violations
                        and report.executed_rules
                        == expected
                        and mode == (
                            "full"
                            if model_name == "M4"
                            else "incremental"
                        )
                    )

                    row = {
                        "factor": factor,
                        "scenario": scenario,
                        "repetition": repetition + 1,
                        "model": model_name,
                        "record_index":
                            item["record_index"],
                        "profile_id": item["profile"],
                        "latency_ms": latency_ms,
                        "array_position": scenario.rsplit("_", 1)[1],
                        "array_length": item["array_length"],
                        "modified_index": get_position(
                            item["array_length"],
                            scenario.rsplit("_", 1)[1]
                        ),
                        "internal_latency_ms":
                            report.validation_time_ms,
                        "rules_executed":
                            len(report.executed_rules),
                        "full_rules": item["full_rules"],
                        "executed_rules": "|".join(
                            report.executed_rules
                        ),
                        "expected_rules": "|".join(
                            expected
                        ),
                        "mode": mode,
                        "correct": correct
                    }

                    raw.append(row)
                    measured.append(latency_ms)

                    if not correct:
                        errors.append(row)

                print(
                    scenario,
                    "| Run:", repetition + 1,
                    "|", model_name,
                    "| Mean:",
                    round(
                        statistics.mean(measured), 6
                    ),
                    "ms"
                )

        del workload

    del expanded


groups = defaultdict(list)

for row in raw:

    key = (
        row["factor"],
        row["scenario"],
        row["model"],
        row["repetition"]
    )

    groups[key].append(row)


per_run = []

for key, rows in sorted(groups.items()):

    factor, scenario, model, repetition = key

    times = [
        row["latency_ms"] for row in rows
    ]

    rules = sum(
        row["rules_executed"] for row in rows
    )

    full_rules = sum(
        row["full_rules"] for row in rows
    )

    per_run.append({
        "factor": factor,
        "scenario": scenario,
        "model": model,
        "repetition": repetition,
        "operations": len(rows),
        "correct": sum(
            row["correct"] for row in rows
        ),
        "mean_ms": statistics.mean(times),
        "median_ms": statistics.median(times),
        "p95_ms": percentile(times, 0.95),
        "rules_executed": rules,
        "full_rules": full_rules,
        "rule_reduction_percent": (
            1 - rules / full_rules
        ) * 100
    })


aggregate_groups = defaultdict(list)

for row in per_run:

    key = (
        row["factor"],
        row["scenario"],
        row["model"]
    )

    aggregate_groups[key].append(row)


aggregate = []

for key, rows in sorted(
    aggregate_groups.items()
):

    factor, scenario, model = key

    means = [
        row["mean_ms"] for row in rows
    ]

    aggregate.append({
        "factor": factor,
        "scenario": scenario,
        "model": model,
        "repetitions": len(rows),
        "operations": sum(
            row["operations"] for row in rows
        ),
        "correct": sum(
            row["correct"] for row in rows
        ),
        "mean_ms": statistics.mean(means),
        "sd_run_mean_ms": statistics.stdev(means),
        "mean_median_ms": statistics.mean(
            row["median_ms"] for row in rows
        ),
        "mean_p95_ms": statistics.mean(
            row["p95_ms"] for row in rows
        ),
        "mean_rules_per_run": statistics.mean(
            row["rules_executed"] for row in rows
        ),
        "rule_reduction_percent": statistics.mean(
            row["rule_reduction_percent"]
            for row in rows
        )
    })


baseline = {
    (row["factor"], row["scenario"]): row
    for row in aggregate
    if row["model"] == "M4"
}

run_baseline = {
    (
        row["factor"],
        row["scenario"],
        row["repetition"]
    ): row["mean_ms"]
    for row in per_run
    if row["model"] == "M4"
}

for row in aggregate:

    key = (row["factor"], row["scenario"])

    full_mean = baseline[key]["mean_ms"]

    row["latency_reduction_vs_M4_percent"] = (
        1 - row["mean_ms"] / full_mean
    ) * 100

    matching = aggregate_groups[
        (
            row["factor"],
            row["scenario"],
            row["model"]
        )
    ]

    row["faster_than_M4_runs"] = sum(
        run["mean_ms"] < run_baseline[
            (
                run["factor"],
                run["scenario"],
                run["repetition"]
            )
        ]
        for run in matching
    )


save_csv("raw_operations.csv", raw)
save_csv("per_run_summary.csv", per_run)
save_csv("aggregate_summary.csv", aggregate)
save_csv("dataset_statistics.csv", dataset_statistics)

save_json("aggregate_summary.json", aggregate)
save_json("correctness_errors.json", errors)
save_json("sample_indices.json", samples)

save_json("experiment_config.json", {
    "seed": SEED,
    "factors": FACTORS,
    "scenarios": SCENARIOS,
    "models": model_names,
    "repetitions": REPETITIONS,
    "warmup_per_model_condition_run": WARMUP,
    "operations_per_run": 120,
    "measured_operations": len(raw),
    "scope": "Application-only valid updates",
    "uniqueness": "Fixed in-memory ID snapshot",
    "database_io": False,
    "trusted_token_overhead": False,
    "document_generation_timed": False,
    "array_change_positions": POSITIONS,
    "position_index_definition": {
        "first": "0",
        "middle": "length // 2",
        "last": "length - 1"
    },
    "profile_mix": {
        "P01": 40,
        "P02": 40,
        "P03": 40
    }
})


print("\n" + "=" * 75)
print("FINAL ARRAY POSITION SUMMARY")

for row in aggregate:

    print(
        row["factor"],
        "|", row["scenario"],
        "|", row["model"],
        "| Mean:",
        round(row["mean_ms"], 6),
        "| P95:",
        round(row["mean_p95_ms"], 6),
        "| Reduction vs M4:",
        round(
            row["latency_reduction_vs_M4_percent"],
            2
        ),
        "%",
        "| Faster runs:",
        row["faster_than_M4_runs"],
        "/5"
    )

print("\nMeasured operations:", len(raw))
print("Expected operations:", 43200)
print("Correctness errors:", len(errors))
print("Results saved:", OUTPUT)

if len(raw) != 43200 or errors:

    raise SystemExit(1)

print("Array position benchmark completed successfully")

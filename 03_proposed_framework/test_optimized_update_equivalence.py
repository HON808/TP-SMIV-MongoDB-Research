import json
import math
import random
import statistics

from pathlib import Path
from copy import deepcopy
from collections import defaultdict

from optimized_incremental_validator import OptimizedIncrementalValidator
from schema_profiler import get_profile

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "02_datasets" / "heterogeneous"

OUTPUT = (
    ROOT / "05_results" / "reproduction_20261218" /
    "optimized_validation"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

SEED = 42

rng = random.Random(SEED)


def load(filename):

    with open(DATA / filename, encoding="utf-8-sig") as f:

        return json.load(f)


clean = load("clean_heterogeneous_1000.json")

corrupted = load("corrupted_heterogeneous_1000.json")

manifest = load("profile_manifest_1000.json")

truth = load("ground_truth_heterogeneous_1000.json")

profiles = {
    item["record_index"]: item["profile_id"]
    for item in manifest
}

ground_truth = {
    item["record_index"]: item
    for item in truth
}

assert len(clean) == 1000
assert len(corrupted) == 1000
assert len(ground_truth) == 100
assert len(profiles) == 1000

assert set(ground_truth) == {
    i for i in range(len(clean))
    if clean[i] != corrupted[i]
}

validator = OptimizedIncrementalValidator()

full = validator.full_validator

owners = {
    document["studentId"]: index
    for index, document in enumerate(clean)
}

assert len(owners) == len(clean)


def uniqueness_callback(record_index):

    def id_exists(student_id):

        return (
            student_id in owners
            and owners[student_id] != record_index
        )

    return id_exists


def recalculate(document, category):

    section = document["courses"][category]

    section["secScore"] = sum(
        score * credit
        for score, credit in zip(
            section["scores"],
            section["credits"]
        )
    ) / sum(section["credits"])

    sections = document["courses"].values()

    document["overall_points"]["w_avg"] = (
        sum(
            s["secScore"] * sum(s["credits"])
            for s in sections
        )
        /
        sum(
            sum(s["credits"])
            for s in sections
        )
    )


def make_valid_update(document, profile_id, index):

    updated = deepcopy(document)

    profile = get_profile(profile_id)

    category = rng.choice(
        profile.course_categories
    )

    section = updated["courses"][category]

    operations = [
        "scores",
        "credits",
        "course_names",
        "birth_year",
        "student_id"
    ]

    if profile_id != "P02":

        operations.append("club")

    operation = rng.choice(operations)

    if operation == "club":

        updated["club"].append("research_club")

    elif operation == "scores":

        old_score = section["scores"][0]

        section["scores"][0] = (
            old_score + 1
            if old_score < 100
            else old_score - 1
        )

        recalculate(updated, category)

    elif operation == "credits":

        section["credits"][0] += 1

        recalculate(updated, category)

    elif operation == "course_names":

        section["courseNames"][0] += " Updated"

    elif operation == "birth_year":

        updated["birth_year"] += 1

    elif operation == "student_id":

        updated["studentId"] = (
            "UPDATED" + str(index).zfill(7)
        )

    assert updated != document

    return updated, operation


# Verify every old document before incremental use.

for index, document in enumerate(clean):

    report = full.validate(
        document,
        uniqueness_callback(index),
        profiles[index]
    )

    if not report.valid:

        raise ValueError(
            "Old document is invalid: " + str(index)
        )

print("Verified old documents:", len(clean))


workload = []

for index, document in enumerate(clean):

    updated, operation = make_valid_update(
        document,
        profiles[index],
        index
    )

    workload.append({
        "record_index": index,
        "new_document": updated,
        "expected_valid": True,
        "expected_rule": None,
        "operation": operation,
        "group": "valid_updates"
    })


for index, item in ground_truth.items():

    workload.append({
        "record_index": index,
        "new_document": corrupted[index],
        "expected_valid": False,
        "expected_rule": item["rule_id"],
        "operation": item["rule_id"],
        "group": "invalid_updates"
    })


rng.shuffle(workload)

results = []

errors = []

for position, item in enumerate(workload):

    index = item["record_index"]

    profile_id = profiles[index]

    old = clean[index]

    new = item["new_document"]

    callback = uniqueness_callback(index)

    # Alternate execution order to reduce order bias.

    if position % 2 == 0:

        m4 = full.validate(
            new, callback, profile_id
        )

        m5_result = validator.validate_update(
            old, new, callback,
            profile_id=profile_id,
            old_profile_id=profile_id,
            old_validated=True,
            policy_unchanged=True
        )

    else:

        m5_result = validator.validate_update(
            old, new, callback,
            profile_id=profile_id,
            old_profile_id=profile_id,
            old_validated=True,
            policy_unchanged=True
        )

        m4 = full.validate(
            new, callback, profile_id
        )

    m5 = m5_result["report"]

    violations4 = [
        v.to_dict() for v in m4.violations
    ]

    violations5 = [
        v.to_dict() for v in m5.violations
    ]

    detected = {
        v.rule_id for v in m5.violations
    }

    equivalent = (
        m4.valid == m5.valid
        and violations4 == violations5
    )

    expected_rule = item["expected_rule"]

    correct = (
        equivalent
        and m5.valid == item["expected_valid"]
        and (
            expected_rule is None
            or expected_rule in detected
        )
    )

    row = {
        "record_index": index,
        "profile_id": profile_id,
        "group": item["group"],
        "operation": item["operation"],
        "expected_valid": item["expected_valid"],
        "expected_rule": expected_rule,
        "m4_valid": m4.valid,
        "m5_valid": m5.valid,
        "equivalent": equivalent,
        "correct": correct,
        "m4_rules": len(m4.executed_rules),
        "m5_rules": len(m5.executed_rules),
        "m5_executed_rules": m5.executed_rules,
        "m4_latency_ms": m4.validation_time_ms,
        "m5_latency_ms": m5.validation_time_ms,
        "changed_paths": m5_result["changed_paths"],
        "mode": m5_result["mode"],
        "violations": violations5
    }

    results.append(row)

    if not correct:

        errors.append(row)


def p95(values):

    ordered = sorted(values)

    return ordered[
        math.ceil(0.95 * len(ordered)) - 1
    ]


def summarize(rows):

    total = len(rows)

    m4_rules = sum(r["m4_rules"] for r in rows)

    m5_rules = sum(r["m5_rules"] for r in rows)

    m4_times = [
        r["m4_latency_ms"] for r in rows
    ]

    m5_times = [
        r["m5_latency_ms"] for r in rows
    ]

    tp = sum(
        not r["expected_valid"] and not r["m5_valid"]
        for r in rows
    )

    tn = sum(
        r["expected_valid"] and r["m5_valid"]
        for r in rows
    )

    fp = sum(
        r["expected_valid"] and not r["m5_valid"]
        for r in rows
    )

    fn = sum(
        not r["expected_valid"] and r["m5_valid"]
        for r in rows
    )

    return {
        "operations": total,
        "equivalent": sum(r["equivalent"] for r in rows),
        "correct": sum(r["correct"] for r in rows),
        "equivalence_rate": (
            sum(r["equivalent"] for r in rows) / total
        ),
        "accepted": sum(r["m5_valid"] for r in rows),
        "rejected": sum(not r["m5_valid"] for r in rows),
        "TP": tp,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "accuracy": (tp + tn) / total,
        "m4_total_rules": m4_rules,
        "m5_total_rules": m5_rules,
        "rules_avoided": m4_rules - m5_rules,
        "rule_reduction_percent": (
            1 - m5_rules / m4_rules
        ) * 100,
        "m4_mean_latency_ms": statistics.mean(m4_times),
        "m5_mean_latency_ms": statistics.mean(m5_times),
        "m4_p95_latency_ms": p95(m4_times),
        "m5_p95_latency_ms": p95(m5_times),
        "fallback_count": sum(
            r["mode"] == "full_fallback"
            for r in rows
        )
    }


groups = defaultdict(list)

operations = defaultdict(list)

profile_groups = defaultdict(list)

for row in results:

    groups[row["group"]].append(row)

    operations[row["operation"]].append(row)

    profile_groups[row["profile_id"]].append(row)


summary = {
    "seed": SEED,
    "overall": summarize(results),
    "by_group": {
        key: summarize(rows)
        for key, rows in groups.items()
    },
    "by_operation": {
        key: summarize(rows)
        for key, rows in operations.items()
    },
    "by_profile": {
        key: summarize(rows)
        for key, rows in profile_groups.items()
    },
    "error_count": len(errors)
}


with open(
    OUTPUT / "update_equivalence_summary.json",
    "w", encoding="utf-8"
) as f:

    json.dump(summary, f, indent=2)


with open(
    OUTPUT / "update_equivalence_raw.json",
    "w", encoding="utf-8"
) as f:

    json.dump(results, f, indent=2, ensure_ascii=False)


with open(
    OUTPUT / "update_equivalence_errors.json",
    "w", encoding="utf-8"
) as f:

    json.dump(errors, f, indent=2, ensure_ascii=False)


print("\n" + "=" * 60)

print("OVERALL UPDATE EXPERIMENT")

print(json.dumps(summary["overall"], indent=2))

print("\nRESULTS BY GROUP")

print(json.dumps(summary["by_group"], indent=2))

print("\nRESULTS BY PROFILE")

print(json.dumps(summary["by_profile"], indent=2))

print("\nErrors:", len(errors))

print("Results saved:", OUTPUT)

if errors:

    raise SystemExit(1)

print("All dataset-level update equivalence tests passed")


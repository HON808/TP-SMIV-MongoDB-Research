import json
from collections import Counter
from pathlib import Path

from schema_aware_validator import SchemaAwareValidator
from schema_profiler import get_profile

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "02_datasets" / "heterogeneous"


def load(filename):
    with open(DATA / filename, encoding="utf-8-sig") as f:
        return json.load(f)


clean = load("clean_heterogeneous_1000.json")
corrupted = load("corrupted_heterogeneous_1000.json")
manifest = load("profile_manifest_1000.json")
truth = load("ground_truth_heterogeneous_1000.json")

profiles = {
    item["record_index"]: item
    for item in manifest
}

truth_map = {
    item["record_index"]: item
    for item in truth
}

assert len(clean) == len(corrupted) == 1000
assert len(manifest) == len(profiles) == 1000
assert len(truth) == len(truth_map) == 100
assert set(profiles) == set(range(1000))
assert len({d["studentId"] for d in clean}) == 1000

assert Counter(
    p["profile_id"] for p in manifest
) == {"P01": 400, "P02": 300, "P03": 300}

assert Counter(
    t["rule_id"] for t in truth
) == {
    rule: 10 for rule in (
        "R01", "R02", "R03", "R04", "R05",
        "R06", "R07", "R09", "SP02", "SP04"
    )
}

changed = {
    i for i in range(len(clean))
    if clean[i] != corrupted[i]
}

assert changed == set(truth_map)

for i, document in enumerate(clean):

    assert profiles[i]["original_studentId"] == document["studentId"]

    profile = get_profile(profiles[i]["profile_id"])

    assert profiles[i]["profile_version"] == profile.version

    if i in truth_map:

        assert truth_map[i]["profile_id"] == profile.profile_id
        assert truth_map[i]["original_studentId"] == document["studentId"]


print("Dataset and manifest checks passed")

order = [
    i for i in range(len(clean))
    if i not in truth_map
] + sorted(truth_map)

validator = SchemaAwareValidator()

results = []


def divide(a, b):
    return a / b if b else None


for name, dataset in [
    ("clean", clean),
    ("corrupted", corrupted)
]:

    existing_ids = set()

    tp = fp = tn = fn = 0

    total_rules = 0
    errors = []

    profile_results = {
        profile_id: {
            "documents": 0,
            "accepted": 0,
            "rejected": 0,
            "rules_executed": 0
        }
        for profile_id in ["P01", "P02", "P03"]
    }

    rule_results = {
        rule_id: {
            "injected": 0,
            "rejected": 0,
            "exact_rule_detected": 0
        }
        for rule_id in sorted({
            t["rule_id"] for t in truth
        })
    }

    for index in order:

        document = dataset[index]

        profile_id = profiles[index]["profile_id"]

        report = validator.validate(
            document,
            id_exists=lambda sid: sid in existing_ids,
            profile_id=profile_id
        )

        expected_invalid = (
            name == "corrupted"
            and index in truth_map
        )

        predicted_invalid = not report.valid

        detected_rules = {
            v.rule_id for v in report.violations
        }

        rule_count = len(report.executed_rules)

        assert rule_count == len(
            get_profile(profile_id).applicable_rules
        )

        total_rules += rule_count

        p = profile_results[profile_id]

        p["documents"] += 1
        p["rules_executed"] += rule_count

        if report.valid:

            p["accepted"] += 1
            existing_ids.add(document["studentId"])

        else:

            p["rejected"] += 1

        if expected_invalid and predicted_invalid:
            tp += 1

        elif not expected_invalid and predicted_invalid:
            fp += 1

        elif expected_invalid and not predicted_invalid:
            fn += 1

        else:
            tn += 1

        if expected_invalid:

            expected_rule = truth_map[index]["rule_id"]

            r = rule_results[expected_rule]

            r["injected"] += 1

            if predicted_invalid:
                r["rejected"] += 1

            if expected_rule in detected_rules:
                r["exact_rule_detected"] += 1

        else:
            expected_rule = None

        if (
            expected_invalid != predicted_invalid
            or (
                expected_invalid
                and expected_rule not in detected_rules
            )
        ):

            errors.append({
                "record_index": index,
                "profile_id": profile_id,
                "expected_invalid": expected_invalid,
                "expected_rule": expected_rule,
                "detected_rules": sorted(detected_rules),
                "report": report.to_dict()
            })

    precision = divide(tp, tp + fp)
    recall = divide(tp, tp + fn)
    f1 = divide(2 * tp, 2 * tp + fp + fn)

    exact_detected = sum(
        r["exact_rule_detected"]
        for r in rule_results.values()
    )

    result = {
        "dataset": name,
        "documents": len(dataset),
        "accepted": tn + fn,
        "rejected": tp + fp,
        "TP": tp,
        "FP": fp,
        "TN": tn,
        "FN": fn,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "accuracy": (tp + tn) / len(dataset),
        "exact_rule_detected": exact_detected,
        "total_rules_executed": total_rules,
        "profile_results": profile_results,
        "rule_results": rule_results,
        "errors": errors
    }

    results.append(result)

    print("\n" + "=" * 50)
    print("Dataset:", name)
    print("Documents:", len(dataset))
    print("Accepted:", tn + fn)
    print("Rejected:", tp + fp)
    print("TP:", tp, "FP:", fp, "TN:", tn, "FN:", fn)
    print("Precision:", precision)
    print("Recall:", recall)
    print("F1:", f1)
    print("Accuracy:", result["accuracy"])
    print("Exact rule detections:", exact_detected)
    print("Total rules executed:", total_rules)
    print("Errors:", len(errors))

    print("\nProfile results:")

    for profile_id, values in profile_results.items():
        print(profile_id, values)

    if name == "corrupted":

        print("\nRule detection results:")

        for rule_id, values in rule_results.items():
            print(rule_id, values)


output = (
    ROOT / "05_results" / "reproduction_20261218" /
    "schema_aware" / "heterogeneous_correctness.json"
)

output.parent.mkdir(parents=True, exist_ok=True)

with open(output, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\nResults saved:", output)

if any(r["errors"] for r in results):
    print("Dataset verification failed")
    raise SystemExit(1)

print("All heterogeneous correctness tests passed")

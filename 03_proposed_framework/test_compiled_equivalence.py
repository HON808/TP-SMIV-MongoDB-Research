import json

from pathlib import Path

from profile_aware_full_validator import ProfileAwareFullValidator
from compiled_schema_validator import CompiledSchemaValidator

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
    item["record_index"]: item["profile_id"]
    for item in manifest
}

truth_map = {
    item["record_index"]: item["rule_id"]
    for item in truth
}

order = [
    i for i in range(len(clean))
    if i not in truth_map
] + sorted(truth_map)

m3 = ProfileAwareFullValidator()
m4 = CompiledSchemaValidator()

results = []

for name, dataset in [
    ("clean", clean),
    ("corrupted", corrupted)
]:

    existing_ids = set()

    matches = 0
    m3_dispatches = 0
    m4_dispatches = 0
    m3_executions = 0
    m4_executions = 0
    m3_skipped = 0

    errors = []

    for index in order:

        document = dataset[index]
        profile_id = profiles[index]

        id_exists = lambda sid: sid in existing_ids

        full_result = m3.validate(
            document,
            id_exists=id_exists,
            profile_id=profile_id
        )

        a = full_result["report"]

        b = m4.validate(
            document,
            id_exists=id_exists,
            profile_id=profile_id
        )

        m3_dispatches += len(
            full_result["dispatched_rules"]
        )

        m3_skipped += len(
            full_result["skipped_rules"]
        )

        m4_dispatches += len(b.executed_rules)

        m3_executions += len(a.executed_rules)
        m4_executions += len(b.executed_rules)

        same = (
            a.valid == b.valid
            and a.executed_rules == b.executed_rules
            and [v.to_dict() for v in a.violations]
            == [v.to_dict() for v in b.violations]
        )

        if same:
            matches += 1

        expected_valid = not (
            name == "corrupted"
            and index in truth_map
        )

        expected_rule = (
            truth_map[index]
            if not expected_valid
            else None
        )

        detected_a = {
            v.rule_id for v in a.violations
        }

        detected_b = {
            v.rule_id for v in b.violations
        }

        correct_rule = (
            expected_rule is None
            or (
                expected_rule in detected_a
                and expected_rule in detected_b
            )
        )

        if (
            not same
            or a.valid != expected_valid
            or b.valid != expected_valid
            or not correct_rule
        ):

            errors.append({
                "record_index": index,
                "profile_id": profile_id,
                "expected_valid": expected_valid,
                "expected_rule": expected_rule,
                "m3": a.to_dict(),
                "m4": b.to_dict()
            })

        if a.valid:
            existing_ids.add(document["studentId"])

    reduction = (
        1 - m4_dispatches / m3_dispatches
    ) * 100

    result = {
        "dataset": name,
        "documents": len(dataset),
        "matching_results": matches,
        "equivalence_rate": matches / len(dataset),
        "m3_rule_dispatches": m3_dispatches,
        "m4_rule_dispatches": m4_dispatches,
        "m3_rule_executions": m3_executions,
        "m4_rule_executions": m4_executions,
        "m3_skipped_rules": m3_skipped,
        "dispatch_reduction_percent": reduction,
        "errors": errors
    }

    results.append(result)

    print("\n" + "=" * 50)
    print("Dataset:", name)
    print("Documents:", len(dataset))
    print("Matching results:", matches)
    print("Equivalence rate:", result["equivalence_rate"])
    print("M3 rule dispatches:", m3_dispatches)
    print("M4 rule dispatches:", m4_dispatches)
    print("M3 actual rule executions:", m3_executions)
    print("M4 actual rule executions:", m4_executions)
    print("M3 skipped rules:", m3_skipped)
    print("Dispatch reduction:", reduction, "%")
    print("Errors:", len(errors))


output = (
    ROOT / "05_results" / "reproduction_20261218" /
    "schema_aware" /
    "compiled_equivalence.json"
)

with open(output, "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\nResults saved:", output)

if any(r["errors"] for r in results):
    raise SystemExit(1)

print("All heterogeneous equivalence tests passed")


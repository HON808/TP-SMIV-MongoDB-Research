import json

from pathlib import Path
from full_validator import FullValidator
from schema_aware_validator import SchemaAwareValidator

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "02_datasets" / "synthetic"


def load(filename):

    with open(
        DATA_DIR / filename,
        encoding="utf-8-sig"
    ) as f:

        return json.load(f)


clean = load("clean_1000.json")
corrupted = load("corrupted_1000.json")
truth = load("ground_truth_1000.json")

invalid_indices = {
    item["record_index"]
    for item in truth
}

assert len(clean) == len(corrupted) == 1000
assert len(invalid_indices) == 100

order = [
    i for i in range(len(clean))
    if i not in invalid_indices
] + sorted(invalid_indices)

full = FullValidator()
schema_aware = SchemaAwareValidator()

results = []

for name, dataset in [
    ("clean", clean),
    ("corrupted", corrupted)
]:

    existing_ids = set()

    matched = 0
    accepted = 0
    rejected = 0
    mismatches = []
    ground_truth_errors = []

    for index in order:

        document = dataset[index]

        id_exists = lambda sid: sid in existing_ids

        m3 = full.validate(
            document,
            id_exists=id_exists
        )

        m4 = schema_aware.validate(
            document,
            id_exists=id_exists,
            profile_id="P01"
        )

        same = (
            m3.valid == m4.valid
            and m3.executed_rules == m4.executed_rules
            and [
                v.to_dict() for v in m3.violations
            ] == [
                v.to_dict() for v in m4.violations
            ]
        )

        if same:

            matched += 1

        else:

            mismatches.append({
                "record_index": index,
                "m3": m3.to_dict(),
                "m4": m4.to_dict()
            })

        expected_valid = not (
            name == "corrupted"
            and index in invalid_indices
        )

        if (
            m3.valid != expected_valid
            or m4.valid != expected_valid
        ):

            ground_truth_errors.append({
                "record_index": index,
                "expected_valid": expected_valid,
                "m3_valid": m3.valid,
                "m4_valid": m4.valid
            })

        if m3.valid:

            accepted += 1
            existing_ids.add(document["studentId"])

        else:

            rejected += 1

    result = {
        "dataset": name,
        "documents": len(dataset),
        "matching_results": matched,
        "accepted_by_m3": accepted,
        "rejected_by_m3": rejected,
        "equivalence_rate": matched / len(dataset),
        "mismatches": mismatches,
        "ground_truth_errors": ground_truth_errors
    }

    results.append(result)

    print("\nDataset:", name)
    print("Documents:", len(dataset))
    print("Matching results:", matched)
    print("Accepted:", accepted)
    print("Rejected:", rejected)
    print("Mismatches:", len(mismatches))
    print("Ground truth errors:", len(ground_truth_errors))
    print(
        "Equivalence rate:",
        result["equivalence_rate"] * 100,
        "%"
    )

output = (
    ROOT / "06_results" /
    "schema_aware" / "equivalence_test.json"
)

output.parent.mkdir(
    parents=True,
    exist_ok=True
)

with open(output, "w", encoding="utf-8") as f:

    json.dump(
        results,
        f,
        indent=2,
        ensure_ascii=False
    )

print("\nResults saved:", output)

if any(
    r["mismatches"] or r["ground_truth_errors"]
    for r in results
):

    raise SystemExit(1)

print("All equivalence tests passed")

import json

from copy import deepcopy
from pathlib import Path

from optimized_incremental_validator import OptimizedIncrementalValidator
from schema_profiler import get_profile

ROOT = Path(__file__).resolve().parents[1]

DATA = ROOT / "02_datasets" / "heterogeneous"


def load(filename):

    with open(DATA / filename, encoding="utf-8-sig") as f:

        return json.load(f)


clean = load("clean_heterogeneous_1000.json")

manifest = load("profile_manifest_1000.json")

validator = OptimizedIncrementalValidator()

samples = {}

for item in manifest:

    profile_id = item["profile_id"]

    if profile_id not in samples:

        samples[profile_id] = deepcopy(
            clean[item["record_index"]]
        )

base = samples["P01"]

category = get_profile("P01").course_categories[0]

tests = []


def add_test(
    name,
    old,
    new,
    expected_valid,
    expected_rules,
    expected_violation=None,
    profile_id="P01",
    old_profile_id=None,
    old_validated=True,
    policy_unchanged=True,
    expected_mode="incremental",
    id_exists=None
):

    tests.append({
        "name": name,
        "old": deepcopy(old),
        "new": deepcopy(new),
        "expected_valid": expected_valid,
        "expected_rules": set(expected_rules),
        "expected_violation": expected_violation,
        "profile_id": profile_id,
        "old_profile_id": (
            old_profile_id
            if old_profile_id is not None
            else profile_id
        ),
        "old_validated": old_validated,
        "policy_unchanged": policy_unchanged,
        "expected_mode": expected_mode,
        "id_exists": (
            id_exists
            if id_exists is not None
            else lambda student_id: False
        )
    })


all_rules = get_profile("P01").applicable_rules

new = deepcopy(base)
new["club"] = ["sports"]

add_test(
    "Valid club update",
    base, new, True,
    ["R02", "R05", "R10"]
)

new = deepcopy(base)
new["club"] = "sports"

add_test(
    "Invalid club type",
    base, new, False,
    ["R02", "R05", "R10"],
    "R10"
)

new = deepcopy(base)
new.pop("club")

add_test(
    "Missing required club",
    base, new, False,
    ["R02", "R05", "R10"],
    "R02"
)

new = deepcopy(base)
new["courses"][category]["secScore"] -= 10

add_test(
    "Incorrect weighted average",
    base, new, False,
    ["R01", "R04", "R05"],
    "R04"
)

new = deepcopy(base)
new["courses"][category]["scores"][0] = 105

add_test(
    "Score outside valid domain",
    base, new, False,
    ["R03", "R04", "R05", "R07"],
    "R03"
)

new = deepcopy(base)
new["courses"][category]["credits"][0] = 0

add_test(
    "Invalid credit",
    base, new, False,
    ["R04", "R05", "R06", "R07"],
    "R06"
)

new = deepcopy(base)
new["courses"][category]["courseNames"].pop()

add_test(
    "Mismatched array lengths",
    base, new, False,
    ["R05", "R07"],
    "R07"
)

new = deepcopy(base)
new["studentId"] = "DUPLICATE"

add_test(
    "Duplicate student ID",
    base, new, False,
    ["R05", "R09"],
    "R05",
    id_exists=lambda student_id: student_id == "DUPLICATE"
)

new = deepcopy(base)
new["studentId"] = 12345

add_test(
    "Invalid student ID type",
    base, new, False,
    ["R05", "R09"],
    "R09"
)

add_test(
    "No document changes",
    base, base, True,
    ["R05"]
)

add_test(
    "External uniqueness state changed",
    base, base, False,
    ["R05"],
    "R05",
    id_exists=lambda student_id: True
)

new = deepcopy(base)
new["birth_year"] += 1

add_test(
    "Unmapped field update",
    base, new, True,
    ["R05"]
)

p02 = samples["P02"]

new = deepcopy(p02)
new["club"] = ["sports"]

add_test(
    "Forbidden club in P02",
    p02, new, False,
    ["R05"],
    "SP02",
    profile_id="P02"
)

p03 = samples["P03"]

new = deepcopy(p03)
new["courses"].pop(category)

add_test(
    "Missing course category in P03",
    p03, new, False,
    ["R01", "R03", "R04", "R05", "R06", "R07"],
    "SP04",
    profile_id="P03"
)

add_test(
    "Unknown old document validity",
    base, base, True,
    all_rules,
    old_validated=False,
    expected_mode="full_fallback"
)

add_test(
    "Changed validation policy",
    base, base, True,
    all_rules,
    policy_unchanged=False,
    expected_mode="full_fallback"
)

add_test(
    "Changed schema profile",
    p02, base, True,
    all_rules,
    old_profile_id="P02",
    expected_mode="full_fallback"
)

add_test(
    "Missing old document",
    None, base, True,
    all_rules,
    expected_mode="full_fallback"
)


results = []

for test in tests:

    result = validator.validate_update(
        old_document=test["old"],
        new_document=test["new"],
        id_exists=test["id_exists"],
        profile_id=test["profile_id"],
        old_profile_id=test["old_profile_id"],
        old_validated=test["old_validated"],
        policy_unchanged=test["policy_unchanged"]
    )

    report = result["report"]

    full = validator.full_validator.validate(
        test["new"],
        test["id_exists"],
        test["profile_id"]
    )

    detected = {
        v.rule_id for v in report.violations
    }

    expected_violation = test["expected_violation"]

    same_violations = (
        [v.to_dict() for v in report.violations]
        ==
        [v.to_dict() for v in full.violations]
    )

    passed = (
        report.valid == test["expected_valid"]
        and report.valid == full.valid
        and same_violations
        and set(result["executed_rules"])
        == test["expected_rules"]
        and result["mode"] == test["expected_mode"]
        and (
            expected_violation is None
            or expected_violation in detected
        )
    )

    print("\nTest:", test["name"])

    print("Mode:", result["mode"])

    print("Changed paths:", result["changed_paths"])

    print("Executed rules:", result["executed_rules"])

    print("Detected violations:", sorted(detected))

    print("Full validation equivalent:", same_violations)

    print(
        "Rule reduction:",
        round(result["rule_reduction_percent"], 2),
        "%"
    )

    print("Result:", "PASS" if passed else "FAIL")

    results.append({
        "test": test["name"],
        "profile_id": test["profile_id"],
        "expected_valid": test["expected_valid"],
        "actual_valid": report.valid,
        "expected_rules": sorted(test["expected_rules"]),
        "executed_rules": result["executed_rules"],
        "changed_paths": result["changed_paths"],
        "mode": result["mode"],
        "fallback_reason": result["fallback_reason"],
        "full_equivalence": same_violations,
        "rule_reduction_percent":
            result["rule_reduction_percent"],
        "violations": [
            v.to_dict() for v in report.violations
        ],
        "passed": passed
    })


output = (
    ROOT / "06_results" /
    "optimized_validation" /
    "incremental_functional_tests.json"
)

output.parent.mkdir(parents=True, exist_ok=True)

with open(output, "w", encoding="utf-8") as f:

    json.dump(results, f, indent=2, ensure_ascii=False)

passed = sum(r["passed"] for r in results)

print("\n" + "=" * 60)

print("Tests passed:", passed, "/", len(results))

print("Results saved:", output)

if passed != len(results):

    raise SystemExit(1)

print("All incremental functional tests passed")


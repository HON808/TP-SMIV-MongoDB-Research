import json
import copy

from pathlib import Path
from schema_aware_validator import SchemaAwareValidator
from schema_profiler import get_profile

ROOT = Path(__file__).resolve().parents[1]

with open(
    ROOT / "02_datasets" / "synthetic" / "clean_1000.json",
    encoding="utf-8-sig"
) as f:

    original = json.load(f)[0]

validator = SchemaAwareValidator()

p01 = copy.deepcopy(original)

p02 = copy.deepcopy(original)
del p02["club"]

p03 = copy.deepcopy(original)

approved = get_profile("P03").course_categories

p03["courses"] = {
    key: value
    for key, value in p03["courses"].items()
    if key in approved
}

p01_missing = copy.deepcopy(p01)
del p01_missing["club"]

p03_missing = copy.deepcopy(p03)
del p03_missing["courses"][approved[0]]

p03_extra = copy.deepcopy(p01)

p02_wrong_score = copy.deepcopy(p02)
p02_wrong_score["courses"][approved[0]]["secScore"] -= 10

p03_wrong_score = copy.deepcopy(p03)
p03_wrong_score["courses"][approved[0]]["secScore"] -= 10

tests = [
    ("Valid P01", p01, "P01", True, None, 9),
    ("Valid P02", p02, "P02", True, None, 7),
    ("Valid P03", p03, "P03", True, None, 9),

    ("P01 missing club",
     p01_missing, "P01", False, "R02", 9),

    ("P02 forbidden club",
     p01, "P02", False, "SP02", 7),

    ("P03 missing category",
     p03_missing, "P03", False, "SP04", 9),

    ("P03 extra categories",
     p03_extra, "P03", False, "SP05", 9),

    ("P02 incorrect weighted score",
     p02_wrong_score, "P02", False, "R04", 7),

    ("P03 incorrect weighted score",
     p03_wrong_score, "P03", False, "R04", 9)
]

results = []

for name, document, profile, expected, expected_rule, count in tests:

    report = validator.validate(
        document,
        id_exists=lambda sid: False,
        profile_id=profile
    )

    detected = sorted({
        v.rule_id for v in report.violations
    })

    passed = (
        report.valid == expected
        and len(report.executed_rules) == count
        and (
            expected_rule is None
            or expected_rule in detected
        )
    )

    print("\nTest:", name)
    print("Profile:", profile)
    print("Expected valid:", expected)
    print("Actual valid:", report.valid)
    print("Detected rules:", detected)
    print("Rules executed:", len(report.executed_rules))
    print("Result:", "PASS" if passed else "FAIL")

    results.append({
        "test": name,
        "profile": profile,
        "expected_valid": expected,
        "passed": passed,
        "report": report.to_dict()
    })

try:

    validator.validate(
        original,
        id_exists=lambda sid: False,
        profile_id="UNKNOWN"
    )

    unknown_rejected = False

except ValueError:

    unknown_rejected = True

results.append({
    "test": "Unknown profile",
    "passed": unknown_rejected
})

print("\nUnknown profile:",
      "PASS" if unknown_rejected else "FAIL")

output = (
    ROOT / "06_results" /
    "schema_aware" / "profile_functional_tests.json"
)

with open(output, "w", encoding="utf-8") as f:

    json.dump(results, f, indent=2, ensure_ascii=False)

passed = sum(r["passed"] for r in results)

print("\n" + "=" * 50)
print("Tests passed:", passed, "/", len(results))
print("Results saved:", output)

if passed != len(results):
    raise SystemExit(1)

import json

from pathlib import Path

from schema_profiler import get_profile
from optimized_dependency_index import NestedFieldPathDependencyIndex
from optimized_change_detector import detect_changed_paths

ROOT = Path(__file__).resolve().parents[1]

index = NestedFieldPathDependencyIndex()

category = get_profile("P01").course_categories[0]

prefix = "courses." + category

all_rules = set(
    get_profile("P01").applicable_rules
)

tests = [
    ("Club change", "P01",
     {"club"}, {"R02", "R10"}),

    ("Scores change", "P01",
     {prefix + ".scores"}, {"R03", "R04", "R07"}),

    ("Credits change", "P01",
     {prefix + ".credits"}, {"R04", "R06", "R07"}),

    ("Weighted score change", "P01",
     {prefix + ".secScore"}, {"R01", "R04"}),

    ("Student ID change", "P01",
     {"studentId"}, {"R05", "R09"}),

    ("Course names change", "P01",
     {prefix + ".courseNames"}, {"R07"}),

    ("Entire category change", "P01",
     {prefix}, {"R01", "R03", "R04", "R06", "R07"}),

    ("Entire courses change", "P01",
     {"courses"}, {"R01", "R03", "R04", "R06", "R07"}),

    ("Multiple field changes", "P01",
     {"club", prefix + ".scores"},
     {"R02", "R03", "R04", "R07", "R10"}),

    ("No changes", "P01", set(), set()),

    ("Root replacement", "P01",
     {"$ROOT"}, all_rules),

    ("P02 club change", "P02",
     {"club"}, set()),

    ("P03 score change", "P03",
     {prefix + ".scores"}, {"R03", "R04", "R07"})
]

results = []

for name, profile_id, changed, expected in tests:

    actual = set(
        index.affected_rules(profile_id, changed)
    )

    passed = actual == expected

    print("\nTest:", name)
    print("Expected:", sorted(expected))
    print("Actual:", sorted(actual))
    print("Result:", "PASS" if passed else "FAIL")

    results.append({
        "test": name,
        "profile": profile_id,
        "changed_paths": sorted(changed),
        "expected_rules": sorted(expected),
        "actual_rules": sorted(actual),
        "passed": passed
    })


change_tests = [
    ("Missing field", {"club": []}, {}, {"club"}),

    ("Null versus missing", {}, {"club": None}, {"club"}),

    ("Array element change",
     {"scores": [80, 90]},
     {"scores": [80, 95]},
     {"scores"}),

    ("Array length change",
     {"scores": [80]},
     {"scores": [80, 90]},
     {"scores"}),

    ("Type change",
     {"score": 80},
     {"score": "80"},
     {"score"}),

    ("Boolean versus number",
     {"score": 1},
     {"score": True},
     {"score"}),

    ("Identical documents",
     {"scores": [80, 90]},
     {"scores": [80, 90]},
     set())
]

for name, old, new, expected in change_tests:

    actual = detect_changed_paths(old, new)

    passed = actual == expected

    print("\nTest:", name)
    print("Expected:", sorted(expected))
    print("Actual:", sorted(actual))
    print("Result:", "PASS" if passed else "FAIL")

    results.append({
        "test": name,
        "expected_paths": sorted(expected),
        "actual_paths": sorted(actual),
        "passed": passed
    })


output = (
    ROOT / "06_results" /
    "optimized_validation" /
    "dependency_functional_tests.json"
)

output.parent.mkdir(parents=True, exist_ok=True)

with open(output, "w", encoding="utf-8") as f:

    json.dump(results, f, indent=2, ensure_ascii=False)

passed = sum(r["passed"] for r in results)

print("\n" + "=" * 50)
print("Tests passed:", passed, "/", len(results))
print("Results saved:", output)

if passed != len(results):

    raise SystemExit(1)


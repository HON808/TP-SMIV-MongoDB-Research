import json
import copy

from pathlib import Path
from full_validator import FullValidator

ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    ROOT / "02_datasets" /
    "synthetic" / "clean_1000.json"
)

with open(DATA_FILE, encoding="utf-8-sig") as f:

    data = json.load(f)

CATEGORY = "public compulsory course(Moral Cultivation)"

validator = FullValidator()

existing_ids = set()

tests = []

valid = copy.deepcopy(data[0])

tests.append(("Valid control", valid, None))

r01 = copy.deepcopy(valid)
r01["courses"][CATEGORY]["secScore"] = "85"
tests.append(("Incorrect data type", r01, "R01"))

r02 = copy.deepcopy(valid)
del r02["club"]
tests.append(("Missing club", r02, "R02"))

r03 = copy.deepcopy(valid)
course = r03["courses"][CATEGORY]
course["scores"][0] = 105

course["secScore"] = sum(
    s * c
    for s, c in zip(
        course["scores"],
        course["credits"]
    )
) / sum(course["credits"])

tests.append(("Invalid score range", r03, "R03"))

r04 = copy.deepcopy(valid)
r04["courses"][CATEGORY]["secScore"] -= 10
tests.append(("Wrong weighted average", r04, "R04"))

r05 = copy.deepcopy(valid)
tests.append(("Duplicate student ID", r05, "R05"))

r06 = copy.deepcopy(valid)
r06["courses"][CATEGORY]["credits"][0] = 0
tests.append(("Invalid credit", r06, "R06"))

r07 = copy.deepcopy(valid)
r07["courses"][CATEGORY]["scores"].pop()
tests.append(("Unequal array lengths", r07, "R07"))

r09 = copy.deepcopy(valid)
r09["studentId"] = 12345
tests.append(("Invalid student ID type", r09, "R09"))

r10 = copy.deepcopy(valid)
r10["club"] = "guitar"
tests.append(("Invalid club type", r10, "R10"))

passed = 0
results = []

for index, (name, document, expected_rule) in enumerate(tests):

    if expected_rule not in ("R05", "R09"):

        document["studentId"] = f"TEST_{index}"

    if expected_rule == "R05":

        existing_ids.add(document["studentId"])

    report = validator.validate(
        document,
        id_exists=lambda sid: sid in existing_ids
    )

    detected = {
        v.rule_id for v in report.violations
    }

    if expected_rule is None:

        success = report.valid

    else:

        success = (
            not report.valid
            and expected_rule in detected
        )

    success = success and len(report.executed_rules) == 9

    if success:
        passed += 1

    print("\nTest:", name)
    print("Expected rule:", expected_rule)
    print("Detected rules:", sorted(detected))
    print("Valid:", report.valid)
    print("Rules executed:", len(report.executed_rules))
    print("Result:", "PASS" if success else "FAIL")

    results.append({
        "test": name,
        "expected_rule": expected_rule,
        "passed": success,
        "report": report.to_dict()
    })

output = (
    ROOT / "06_results" /
    "full_validation" / "functional_tests.json"
)

output.parent.mkdir(parents=True, exist_ok=True)

with open(output, "w", encoding="utf-8") as f:

    json.dump(results, f, indent=2, ensure_ascii=False)

print("\n" + "=" * 50)
print("Tests passed:", passed, "/", len(tests))
print("Results saved:", output)

if passed != len(tests):
    raise SystemExit(1)

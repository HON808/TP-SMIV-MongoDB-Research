import json
import copy

from pathlib import Path
from pymongo import MongoClient
from pymongo.errors import WriteError, DuplicateKeyError

ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = (
    ROOT / "02_datasets" /
    "synthetic" / "clean_1000.json"
)

CATEGORY = "public compulsory course(Moral Cultivation)"

with open(DATA_FILE, encoding="utf-8-sig") as f:
    clean_data = json.load(f)

client = MongoClient(
    "mongodb://127.0.0.1:27017",
    serverSelectionTimeoutMS=5000
)

collection = client[
    "tp_smiv_research"
]["students_native"]

tests = []

# Valid control
valid = copy.deepcopy(clean_data[0])
valid["studentId"] = "TEST_VALID"
tests.append(("Valid control", valid, True))

# R01: incorrect numeric type
r01 = copy.deepcopy(valid)
r01["studentId"] = "TEST_R01"
r01["courses"][CATEGORY]["secScore"] = str(
    r01["courses"][CATEGORY]["secScore"]
)
tests.append(("R01 - Incorrect data type", r01, False))

# R02: missing required field
r02 = copy.deepcopy(valid)
r02["studentId"] = "TEST_R02"
del r02["club"]
tests.append(("R02 - Missing club", r02, False))

# R03: score outside valid range
r03 = copy.deepcopy(valid)
r03["studentId"] = "TEST_R03"

course = r03["courses"][CATEGORY]

course["scores"][0] = 105

course["secScore"] = sum(
    score * credit
    for score, credit in zip(
        course["scores"],
        course["credits"]
    )
) / sum(course["credits"])

tests.append(("R03 - Invalid score range", r03, False))

# R04: incorrect weighted average
r04 = copy.deepcopy(valid)
r04["studentId"] = "TEST_R04"
r04["courses"][CATEGORY]["secScore"] -= 10
tests.append(("R04 - Incorrect weighted average", r04, False))

# R05: duplicate student ID
r05 = copy.deepcopy(valid)
tests.append(("R05 - Duplicate student ID", r05, False))

test_ids = [
    "TEST_VALID",
    "TEST_R01",
    "TEST_R02",
    "TEST_R03",
    "TEST_R04"
]

collection.delete_many({
    "studentId": {"$in": test_ids}
})

passed = 0

try:

    for name, document, expected_acceptance in tests:

        try:

            collection.insert_one(
                copy.deepcopy(document)
            )

            accepted = True
            error_code = None

        except DuplicateKeyError as e:

            accepted = False
            error_code = e.code

        except WriteError as e:

            if e.code != 121:
                raise

            accepted = False
            error_code = e.code

        success = accepted == expected_acceptance

        if success:
            passed += 1

        print("\n" + name)
        print("Expected:", "ACCEPT" if expected_acceptance else "REJECT")
        print("Actual:", "ACCEPT" if accepted else "REJECT")
        print("Error code:", error_code)
        print("Test:", "PASS" if success else "FAIL")

    print("\n" + "=" * 50)
    print("Tests passed:", passed, "/", len(tests))

finally:

    collection.delete_many({
        "studentId": {"$in": test_ids}
    })

    client.close()

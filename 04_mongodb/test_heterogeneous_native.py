import json
import copy

from pathlib import Path
from datetime import datetime

from pymongo import MongoClient
from pymongo.errors import (
    DuplicateKeyError,
    WriteError
)

from setup_heterogeneous_database import (
    create_heterogeneous_collection,
    DATABASE_NAME,
    MONGO_URI
)

from heterogeneous_native_validator import (
    POLICY_VERSION
)


ROOT = Path(__file__).resolve().parents[1]

DATA_DIR = (
    ROOT / "02_datasets" / "heterogeneous"
)

OUTPUT = (
    ROOT / "06_results" / "mongodb_integration"
)

OUTPUT.mkdir(parents=True, exist_ok=True)


def load_json(filename):

    return json.loads(
        (DATA_DIR / filename).read_text(
            encoding="utf-8-sig"
        )
    )


clean = load_json(
    "clean_heterogeneous_1000.json"
)

manifest = load_json(
    "profile_manifest_1000.json"
)

profiles = {
    row["record_index"]: row["profile_id"]
    for row in manifest
}

examples = {}

for index, profile_id in profiles.items():

    if profile_id not in examples:

        examples[profile_id] = clean[index]


def make_document(profile_id, student_id):

    document = copy.deepcopy(
        examples[profile_id]
    )

    document["studentId"] = student_id

    document["_profile_id"] = profile_id
    document["_profile_version"] = 1
    document["_revision"] = 1
    document["_validation_policy"] = POLICY_VERSION

    return document


tests = []


def add_test(name, document, expected):

    tests.append({
        "name": name,
        "document": document,
        "expected": expected
    })


# Valid profile tests

for profile_id in ("P01", "P02", "P03"):

    add_test(
        "Valid " + profile_id,
        make_document(
            profile_id,
            "TEST_VALID_" + profile_id
        ),
        True
    )


# R01: Incorrect section score type

doc = make_document("P01", "TEST_R01")

section = next(iter(doc["courses"].values()))

section["secScore"] = str(section["secScore"])

add_test("R01 Incorrect score type", doc, False)


# R02: Required club missing

doc = make_document("P01", "TEST_R02")

doc.pop("club")

add_test("R02 Missing club", doc, False)


# R03: Score exceeds maximum

doc = make_document("P01", "TEST_R03")

section = next(iter(doc["courses"].values()))

section["scores"][0] = 105

section["secScore"] = (
    sum(
        s * c for s, c in zip(
            section["scores"],
            section["credits"]
        )
    ) / sum(section["credits"])
)

add_test("R03 Score exceeds 100", doc, False)


# R04: Incorrect weighted average

doc = make_document("P01", "TEST_R04")

section = next(iter(doc["courses"].values()))

section["secScore"] -= 10

add_test("R04 Incorrect weighted average", doc, False)


# R05: Duplicate student ID

doc = make_document(
    "P01",
    "TEST_VALID_P01"
)

add_test("R05 Duplicate student ID", doc, False)


# R06: Invalid credits

doc = make_document("P01", "TEST_R06")

section = next(iter(doc["courses"].values()))

section["credits"][0] = 0

if sum(section["credits"]) > 0:

    section["secScore"] = (
        sum(
            s * c for s, c in zip(
                section["scores"],
                section["credits"]
            )
        ) / sum(section["credits"])
    )

add_test("R06 Zero credit", doc, False)


# R07: Inconsistent array lengths

doc = make_document("P01", "TEST_R07")

section = next(iter(doc["courses"].values()))

section["courseNames"].pop()

add_test("R07 Inconsistent arrays", doc, False)


# R09: Incorrect student ID type

doc = make_document("P01", "TEST_R09")

doc["studentId"] = 123456

add_test("R09 Incorrect ID type", doc, False)


# R10: Incorrect club type

doc = make_document("P01", "TEST_R10")

doc["club"] = "photography"

add_test("R10 Incorrect club type", doc, False)


# SP02: Forbidden club in P02

doc = make_document("P02", "TEST_SP02")

doc["club"] = ["photography"]

add_test("SP02 Forbidden club", doc, False)


# SP03: Invalid courses object

doc = make_document("P01", "TEST_SP03")

doc["courses"] = []

add_test("SP03 Invalid courses object", doc, False)


# SP04: Missing category

doc = make_document("P03", "TEST_SP04")

category = next(iter(doc["courses"]))

doc["courses"].pop(category)

add_test("SP04 Missing category", doc, False)


# SP05: Unapproved category

doc = make_document("P03", "TEST_SP05")

section = next(iter(doc["courses"].values()))

doc["courses"]["Unapproved category"] = (
    copy.deepcopy(section)
)

add_test("SP05 Extra category", doc, False)


# Invalid profile metadata

doc = make_document("P01", "TEST_PROFILE")

doc["_profile_id"] = "P99"

add_test("Unknown profile", doc, False)


doc = make_document("P01", "TEST_VERSION")

doc["_profile_version"] = 99

add_test("Invalid profile version", doc, False)


doc = make_document("P01", "TEST_REVISION")

doc["_revision"] = 0

add_test("Invalid revision", doc, False)


doc = make_document("P01", "TEST_POLICY")

doc["_validation_policy"] = "UNKNOWN"

add_test("Invalid validation policy", doc, False)


doc = make_document("P01", "TEST_METADATA")

doc.pop("_profile_id")

add_test("Missing profile metadata", doc, False)


# Execute actual MongoDB tests

run_id = datetime.now().strftime(
    "%Y%m%d_%H%M%S_%f"
)

collection_name = (
    "heterogeneous_functional_" + run_id
)

results = []


with MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
) as client:

    client.admin.command("ping")

    db = client[DATABASE_NAME]

    collection = create_heterogeneous_collection(
        db,
        collection_name
    )

    for test in tests:

        error_code = None

        try:

            collection.insert_one(
                copy.deepcopy(test["document"])
            )

            accepted = True

        except DuplicateKeyError as e:

            accepted = False
            error_code = e.code

        except WriteError as e:

            if e.code != 121:
                raise

            accepted = False
            error_code = e.code

        passed = (
            accepted == test["expected"]
        )

        if test["name"].startswith("R05"):

            passed = passed and error_code == 11000

        result = {
            "test": test["name"],
            "expected_accepted": test["expected"],
            "actual_accepted": accepted,
            "error_code": error_code,
            "passed": passed
        }

        results.append(result)

        print(
            "PASS" if passed else "FAIL",
            "|",
            test["name"],
            "| Accepted:",
            accepted,
            "| Error:",
            error_code
        )

    stored_records = collection.count_documents({})

    passed_count = sum(
        r["passed"] for r in results
    )

    summary = {
        "run_id": run_id,
        "mongodb_version":
            client.server_info()["version"],
        "collection": collection_name,
        "total_tests": len(results),
        "passed": passed_count,
        "failed": len(results) - passed_count,
        "stored_records": stored_records,
        "results": results
    }

    output_file = OUTPUT / (
        "native_functional_" + run_id + ".json"
    )

    output_file.write_text(
        json.dumps(
            summary,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )

    print("\n" + "=" * 60)

    print("Total tests:", len(results))
    print("Passed:", passed_count)
    print("Failed:", len(results) - passed_count)
    print("Stored records:", stored_records)
    print("Results saved:", output_file)

    if passed_count != len(results):

        raise SystemExit(1)

    assert stored_records == 3

    print("All heterogeneous MongoDB tests passed")

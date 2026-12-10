import sys
import json
import time

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

JSONCURER_SRC = (
    ROOT / "01_baseline" /
    "JsonCurer" / "backend" / "src"
)

sys.path.insert(0, str(JSONCURER_SRC))

from schemaSimGen import aggregated_schema

DATA = ROOT / "02_datasets" / "heterogeneous"

OUTPUT = (
    ROOT / "06_results" /
    "schema_aware" / "jsoncurer_schema_inspection"
)

OUTPUT.mkdir(parents=True, exist_ok=True)


def load(filename):

    with open(DATA / filename, encoding="utf-8-sig") as f:

        return json.load(f)


clean = load("clean_heterogeneous_1000.json")
manifest = load("profile_manifest_1000.json")

profiles = {
    item["record_index"]: item["profile_id"]
    for item in manifest
}


def inspect_schema(value, label):

    print("\nObject:", label)
    print("Python type:", type(value).__name__)

    if isinstance(value, dict):

        print("Top-level keys:", list(value.keys()))

    elif isinstance(value, list):

        print("List length:", len(value))

        if value:

            print(
                "First element type:",
                type(value[0]).__name__
            )

            if isinstance(value[0], dict):

                print(
                    "First element keys:",
                    list(value[0].keys())
                )

    preview = json.dumps(
        value,
        indent=2,
        ensure_ascii=False,
        default=str
    )

    print("Preview:")
    print(preview[:2500])


def save(filename, value):

    with open(
        OUTPUT / filename,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            value,
            f,
            indent=2,
            ensure_ascii=False,
            default=str
        )


for profile_id in ["P01", "P02", "P03"]:

    documents = [
        document
        for index, document in enumerate(clean)
        if profiles[index] == profile_id
    ]

    print("\n" + "=" * 60)
    print("Profile:", profile_id)
    print("Reference documents:", len(documents))

    start = time.perf_counter()

    schema, vis_tree = aggregated_schema(
        documents,
        dict_sim=0.5,
        arr_sim=0.5
    )

    elapsed = (
        time.perf_counter() - start
    ) * 1000

    print("Schema extraction time (ms):", elapsed)

    inspect_schema(schema, "Aggregated schema")
    inspect_schema(vis_tree, "Visualisation tree")

    save(
        profile_id + "_aggregated_schema.json",
        schema
    )

    save(
        profile_id + "_visualisation_tree.json",
        vis_tree
    )

    save(
        profile_id + "_metadata.json",
        {
            "profile_id": profile_id,
            "documents": len(documents),
            "dict_similarity": 0.5,
            "array_similarity": 0.5,
            "schema_extraction_ms": elapsed
        }
    )

print("\nSchema inspection completed")
print("Results saved to:", OUTPUT)

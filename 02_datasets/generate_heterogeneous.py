import sys
import json
import copy
import random

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0, str(ROOT / "03_proposed_framework")
)

from schema_profiler import get_profile

SOURCE = (
    ROOT / "02_datasets" /
    "synthetic" / "clean_1000.json"
)

OUTPUT = (
    ROOT / "02_datasets" / "heterogeneous_reproduction"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

SEED = 42
rng = random.Random(SEED)

with open(SOURCE, encoding="utf-8-sig") as f:
    source = json.load(f)

assert len(source) == 1000

assignments = (
    ["P01"] * 400 +
    ["P02"] * 300 +
    ["P03"] * 300
)

rng.shuffle(assignments)

clean = []
manifest = []


def recalculate_section(section):

    section["secScore"] = (
        sum(
            s * c for s, c in zip(
                section["scores"],
                section["credits"]
            )
        ) / sum(section["credits"])
    )


def recalculate_overall(document):

    weighted_sum = 0
    total_credits = 0

    for section in document["courses"].values():

        weighted_sum += sum(
            s * c for s, c in zip(
                section["scores"],
                section["credits"]
            )
        )

        total_credits += sum(section["credits"])

    document["overall_points"]["w_avg"] = (
        weighted_sum / total_credits
    )


for index, original in enumerate(source):

    document = copy.deepcopy(original)

    profile_id = assignments[index]
    profile = get_profile(profile_id)

    if profile_id == "P02":

        document.pop("club", None)

    if profile_id == "P03":

        document["courses"] = {
            key: value
            for key, value in document["courses"].items()
            if key in profile.course_categories
        }

        recalculate_overall(document)

    clean.append(document)

    manifest.append({
        "record_index": index,
        "original_studentId": document["studentId"],
        "profile_id": profile_id,
        "profile_version": profile.version
    })


corrupted = copy.deepcopy(clean)

ground_truth = []
used_indices = set()


def choose_indices(allowed_profiles):

    candidates = [
        i for i, profile in enumerate(assignments)
        if profile in allowed_profiles
        and i not in used_indices
    ]

    selected = rng.sample(candidates, 10)

    used_indices.update(selected)

    return selected


rules = [
    ("R01", ["P01", "P02", "P03"]),
    ("R02", ["P01", "P03"]),
    ("R03", ["P01", "P02", "P03"]),
    ("R04", ["P01", "P02", "P03"]),
    ("R05", ["P01", "P02", "P03"]),
    ("R06", ["P01", "P02", "P03"]),
    ("R07", ["P01", "P02", "P03"]),
    ("R09", ["P01", "P02", "P03"]),
    ("SP02", ["P02"]),
    ("SP04", ["P03"])
]

selected_by_rule = {
    rule_id: choose_indices(profiles)
    for rule_id, profiles in rules
}

duplicate_targets = [
    clean[i]["studentId"]
    for i in range(len(clean))
    if i not in used_indices
][:10]

for rule_id, indices in selected_by_rule.items():

    for position, index in enumerate(indices):

        document = corrupted[index]

        category = next(iter(document["courses"]))
        section = document["courses"][category]

        prefix = "courses." + category

        if rule_id == "R01":

            path = prefix + ".secScore"
            old = section["secScore"]
            new = str(old)
            section["secScore"] = new

        elif rule_id == "R02":

            path = "club"
            old = document.pop("club")
            new = None

        elif rule_id == "R03":

            path = prefix + ".scores[0]"
            old = section["scores"][0]
            new = 105

            section["scores"][0] = new

            recalculate_section(section)
            recalculate_overall(document)

        elif rule_id == "R04":

            path = prefix + ".secScore"
            old = section["secScore"]
            new = old - 10
            section["secScore"] = new

        elif rule_id == "R05":

            path = "studentId"
            old = document["studentId"]
            new = duplicate_targets[position]
            document["studentId"] = new

        elif rule_id == "R06":

            path = prefix + ".credits[0]"
            old = section["credits"][0]
            new = 0
            section["credits"][0] = new

            recalculate_section(section)
            recalculate_overall(document)

        elif rule_id == "R07":

            path = prefix + ".courseNames"
            old = copy.deepcopy(section["courseNames"])
            section["courseNames"].pop()
            new = copy.deepcopy(section["courseNames"])

        elif rule_id == "R09":

            path = "studentId"
            old = document["studentId"]
            new = 900000 + index
            document["studentId"] = new

        elif rule_id == "SP02":

            path = "club"
            old = None
            new = ["guitar"]
            document["club"] = new

        elif rule_id == "SP04":

            path = prefix
            old = document["courses"].pop(category)
            new = None

            recalculate_overall(document)

        ground_truth.append({
            "record_index": index,
            "original_studentId": clean[index]["studentId"],
            "profile_id": assignments[index],
            "rule_id": rule_id,
            "field_path": path,
            "original_value": old,
            "injected_value": new
        })


def save(filename, data):

    with open(
        OUTPUT / filename,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=2,
            ensure_ascii=False
        )


assert len(clean) == len(corrupted) == 1000
assert len(ground_truth) == len(used_indices) == 100

changed = [
    i for i in range(len(clean))
    if clean[i] != corrupted[i]
]

assert set(changed) == used_indices

save("clean_heterogeneous_1000.json", clean)
save("corrupted_heterogeneous_1000.json", corrupted)
save("profile_manifest_1000.json", manifest)
save("ground_truth_heterogeneous_1000.json", ground_truth)

print("Heterogeneous dataset generation completed")
print("Random seed:", SEED)
print("Clean documents:", len(clean))
print("Corrupted dataset documents:", len(corrupted))
print("Modified documents:", len(changed))
print("Unchanged documents:", len(clean) - len(changed))

for profile_id in ["P01", "P02", "P03"]:

    print(profile_id, assignments.count(profile_id))

for rule_id, indices in selected_by_rule.items():

    print(rule_id, len(indices), "injected violations")

print("Files saved to:", OUTPUT)

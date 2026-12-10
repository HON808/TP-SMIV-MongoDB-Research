
import json
import copy
from pathlib import Path

source = Path("backend/data/case1/data.json")

with open(source, "r", encoding="utf-8") as f:
    original = json.load(f)

output = Path("research_data/semantic_test")
output.mkdir(parents=True, exist_ok=True)

category = "public compulsory course(Moral Cultivation)"

test_a = copy.deepcopy(original)

test_b = copy.deepcopy(original)
test_b[0]["courses"][category]["secScore"] = str(
    test_b[0]["courses"][category]["secScore"]
)

test_c = copy.deepcopy(original)
test_c[0]["courses"][category]["secScore"] = 85

datasets = {
    "test_A_original.json": test_a,
    "test_B_structural.json": test_b,
    "test_C_semantic.json": test_c
}

for filename, data in datasets.items():
    with open(output / filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Created: {output / filename}")
    print(f"Records: {len(data)}")

print("All test datasets generated successfully.")

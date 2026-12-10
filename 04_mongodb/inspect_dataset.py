import json
from pathlib import Path

root = Path.cwd()
data_dir = root / "02_datasets" / "synthetic"

for filename in [
    "clean_1000.json",
    "corrupted_1000.json",
    "ground_truth_1000.json"
]:
    with open(data_dir / filename, encoding="utf-8-sig") as f:
        data = json.load(f)

    print("\n" + "=" * 60)
    print("Dataset:", filename)
    print("Total records:", len(data))
    print("First record:")
    print(json.dumps(data[0], indent=2, ensure_ascii=False))

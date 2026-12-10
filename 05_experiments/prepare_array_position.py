from pathlib import Path

ROOT = Path.cwd()

source = ROOT / "05_experiments" / "run_document_complexity.py"

target = ROOT / "05_experiments" / "run_array_position_sensitivity.py"

text = source.read_text(encoding="utf-8-sig")


def replace_once(old, new):

    global text

    count = text.count(old)

    if count != 1:
        raise ValueError(
            f"Expected one match, found {count}: {old[:80]}"
        )

    text = text.replace(old, new, 1)


replace_once(
    '/ "document_complexity"',
    '/ "array_position_sensitivity"'
)

replace_once(
    'FACTORS = [1, 5, 10, 25, 50]',
    'FACTORS = [1, 10, 50]'
)

start = text.index("SCENARIOS = [")
end = text.index("\n]", start) + 2

text = (
    text[:start]
    + '''POSITIONS = ["first", "middle", "last"]

SCENARIOS = [
    f"{scenario}_{position}"
    for scenario in ["U3_course_name", "U4_score"]
    for position in POSITIONS
]'''
    + text[end:]
)

start = text.index("def make_update(")
end = text.index("def selected_indices(", start)

text = (
    text[:start]
    + '''def get_position(length, position):

    if position == "first":
        return 0

    if position == "middle":
        return length // 2

    if position == "last":
        return length - 1

    raise ValueError(position)


def make_update(old, scenario, index):

    new = deepcopy(old)

    base_scenario, position = scenario.rsplit("_", 1)

    category = next(iter(new["courses"]))
    section = new["courses"][category]

    if base_scenario == "U3_course_name":

        array = section["courseNames"]

        selected_index = get_position(
            len(array), position
        )

        array[selected_index] += " Updated"

    elif base_scenario == "U4_score":

        array = section["scores"]

        selected_index = get_position(
            len(array), position
        )

        score = array[selected_index]

        array[selected_index] = (
            score + 1 if score < 100 else score - 1
        )

        recalculate(new)

    else:
        raise ValueError(scenario)

    assert old != new

    return new


'''
    + text[end:]
)

replace_once(
    'def expected_rules(profile_id, scenario):',
    '''def expected_rules(profile_id, scenario):

    scenario = scenario.rsplit("_", 1)[0]'''
)

replace_once(
    'SEED + repetition\n                + scenario_number * 100',
    'SEED + repetition\n                + (scenario_number // 3) * 100'
)

replace_once(
    '"old": old,\n                "new": new,',
    '''"old": old,
                "new": new,
                "array_length": len(
                    next(iter(old["courses"].values()))[
                        "courseNames"
                        if scenario.startswith("U3")
                        else "scores"
                    ]
                ),'''
)

replace_once(
    '"internal_latency_ms":',
    '''"array_position": scenario.rsplit("_", 1)[1],
                        "array_length": item["array_length"],
                        "modified_index": get_position(
                            item["array_length"],
                            scenario.rsplit("_", 1)[1]
                        ),
                        "internal_latency_ms":'''
)

text = text.replace("60000", "43200")

replace_once(
    '"array_change_position": "First element",',
    '''"array_change_positions": POSITIONS,
    "position_index_definition": {
        "first": "0",
        "middle": "length // 2",
        "last": "length - 1"
    },'''
)

start = text.index('    "profile_mix_U2":')
end = text.index('\n})', start)

text = (
    text[:start]
    + '''    "profile_mix": {
        "P01": 40,
        "P02": 40,
        "P03": 40
    }'''
    + text[end:]
)

text = text.replace(
    "FINAL COMPLEXITY SUMMARY",
    "FINAL ARRAY POSITION SUMMARY"
)

text = text.replace(
    "Complexity benchmark completed successfully",
    "Array position benchmark completed successfully"
)

compile(text, str(target), "exec")

if target.exists():
    raise FileExistsError(target)

target.write_text(text, encoding="utf-8")

print("Source:", source)
print("Generated:", target)
print("Syntax verification: PASSED")
print("Original benchmark remains unchanged")

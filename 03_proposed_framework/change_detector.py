def detect_changed_paths(old, new, path=""):

    changed = set()

    current_path = path or "$ROOT"

    if type(old) is not type(new):

        return {current_path}

    if isinstance(old, dict):

        keys = set(old) | set(new)

        for key in keys:

            next_path = (
                path + "." + key
                if path
                else key
            )

            if key not in old or key not in new:

                changed.add(next_path)

            else:

                changed.update(
                    detect_changed_paths(
                        old[key],
                        new[key],
                        next_path
                    )
                )

    elif isinstance(old, list):

        if len(old) != len(new):

            changed.add(current_path)

        else:

            for old_item, new_item in zip(old, new):

                if detect_changed_paths(
                    old_item, new_item
                ):

                    changed.add(current_path)

                    break

    elif old != new:

        changed.add(current_path)

    return changed


if __name__ == "__main__":

    old = {
        "studentId": "S001",
        "club": ["music"],
        "courses": {
            "Mathematics": {
                "scores": [80, 90],
                "credits": [3, 4],
                "secScore": 85.7142857
            }
        }
    }

    new = {
        "studentId": "S001",
        "club": ["sports"],
        "courses": {
            "Mathematics": {
                "scores": [80, 95],
                "credits": [3, 4],
                "secScore": 88.5714286
            }
        }
    }

    print("Changed paths:")

    for path in sorted(
        detect_changed_paths(old, new)
    ):

        print(path)

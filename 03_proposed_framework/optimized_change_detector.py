def same_value(old, new):

    if type(old) is not type(new):
        return False

    if isinstance(old, list):

        if len(old) != len(new):
            return False

        return all(
            same_value(a, b)
            for a, b in zip(old, new)
        )

    if isinstance(old, dict):

        if old.keys() != new.keys():
            return False

        return all(
            same_value(old[key], new[key])
            for key in old
        )

    return old == new


def detect_changed_paths(old, new, path=""):

    changed = set()

    def walk(a, b, current):

        if type(a) is not type(b):

            changed.add(current or "$ROOT")
            return

        if isinstance(a, dict):

            for key, old_value in a.items():

                next_path = (
                    current + "." + key
                    if current else key
                )

                if key not in b:

                    changed.add(next_path)

                else:

                    walk(
                        old_value,
                        b[key],
                        next_path
                    )

            for key in b.keys() - a.keys():

                next_path = (
                    current + "." + key
                    if current else key
                )

                changed.add(next_path)

        elif isinstance(a, list):

            if not same_value(a, b):

                changed.add(current or "$ROOT")

        elif a != b:

            changed.add(current or "$ROOT")

    walk(old, new, path)

    return changed

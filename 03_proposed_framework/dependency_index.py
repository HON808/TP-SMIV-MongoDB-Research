from compiled_plan_loader import CompiledPlanLoader


def normalize_path(path):

    return path.replace("[]", "")


def paths_overlap(first, second):

    first = normalize_path(first)
    second = normalize_path(second)

    return (
        first == second
        or first.startswith(second + ".")
        or second.startswith(first + ".")
    )


class NestedFieldPathDependencyIndex:

    def __init__(self, loader=None):

        self.loader = loader or CompiledPlanLoader()

        self.indexes = {}

        for profile_id in ["P01", "P02", "P03"]:

            plan = self.loader.get_plan(profile_id)

            index = {}

            for mapping in plan["rule_mappings"]:

                rule_id = mapping["rule_id"]

                for path in mapping["field_paths"]:

                    path = normalize_path(path)

                    index.setdefault(path, set()).add(
                        rule_id
                    )

            self.indexes[profile_id] = index

    def affected_rules(self, profile_id, changed_paths):

        plan = self.loader.get_plan(profile_id)

        index = self.indexes[profile_id]

        affected = set()

        for changed in changed_paths:

            if changed == "$ROOT":

                return list(plan["applicable_rules"])

            for dependency, rule_ids in index.items():

                if paths_overlap(changed, dependency):

                    affected.update(rule_ids)

        return [
            rule_id
            for rule_id in plan["applicable_rules"]
            if rule_id in affected
        ]

    def get_index(self, profile_id):

        return {
            path: sorted(rules)
            for path, rules
            in self.indexes[profile_id].items()
        }


if __name__ == "__main__":

    dependency_index = NestedFieldPathDependencyIndex()

    for profile_id in ["P01", "P02", "P03"]:

        print("\nProfile:", profile_id)

        index = dependency_index.get_index(profile_id)

        print("Indexed paths:", len(index))

        for path, rules in index.items():

            print(path, "->", rules)

    print("\nDependency indexes created successfully")

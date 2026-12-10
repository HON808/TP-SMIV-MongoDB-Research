from compiled_plan_loader import CompiledPlanLoader


def normalize_path(path):

    return path.replace("[]", "")


class NestedFieldPathDependencyIndex:

    def __init__(self, loader=None):

        self.loader = loader or CompiledPlanLoader()

        self.indexes = {}
        self.prefix_indexes = {}
        self.applicable_rules = {}

        for profile_id in ["P01", "P02", "P03"]:

            plan = self.loader.get_plan(profile_id)

            exact = {}
            prefixes = {}

            self.applicable_rules[profile_id] = tuple(
                plan["applicable_rules"]
            )

            for mapping in plan["rule_mappings"]:

                rule_id = mapping["rule_id"]

                for raw_path in mapping["field_paths"]:

                    path = normalize_path(raw_path)

                    exact.setdefault(
                        path, set()
                    ).add(rule_id)

                    parts = path.split(".")

                    for i in range(1, len(parts) + 1):

                        prefix = ".".join(parts[:i])

                        prefixes.setdefault(
                            prefix, set()
                        ).add(rule_id)

            self.indexes[profile_id] = exact

            self.prefix_indexes[profile_id] = prefixes

    def affected_rules(self, profile_id, changed_paths):

        applicable = self.applicable_rules[profile_id]

        exact = self.indexes[profile_id]

        prefixes = self.prefix_indexes[profile_id]

        affected = set()

        for raw_path in changed_paths:

            if raw_path == "$ROOT":

                return list(applicable)

            path = normalize_path(raw_path)

            affected.update(
                prefixes.get(path, ())
            )

            parts = path.split(".")

            for i in range(1, len(parts) + 1):

                ancestor = ".".join(parts[:i])

                affected.update(
                    exact.get(ancestor, ())
                )

        return [
            rule_id
            for rule_id in applicable
            if rule_id in affected
        ]

    def get_index(self, profile_id):

        return {
            path: sorted(rules)
            for path, rules
            in self.indexes[profile_id].items()
        }

    def get_prefix_index(self, profile_id):

        return {
            path: sorted(rules)
            for path, rules
            in self.prefix_indexes[profile_id].items()
        }

from error_report import Violation


def check_profile_constraints(document, profile):

    errors = []

    for field in profile.required_fields:

        if field not in document:

            errors.append(Violation(
                rule_id="SP01",
                layer="Schema",
                field_path=field,
                message="Required profile field missing",
                expected="Field must exist",
                actual=None
            ))

    if profile.profile_id == "P02" and "club" in document:

        errors.append(Violation(
            rule_id="SP02",
            layer="Schema",
            field_path="club",
            message="Field not permitted by profile",
            expected="Field must be absent",
            actual=document["club"]
        ))

    courses = document.get("courses")

    if not isinstance(courses, dict):

        errors.append(Violation(
            rule_id="SP03",
            layer="Schema",
            field_path="courses",
            message="Courses must be an object",
            expected="JSON object",
            actual=courses
        ))

        return errors

    expected = set(profile.course_categories)
    actual = set(courses.keys())

    for category in sorted(expected - actual):

        errors.append(Violation(
            rule_id="SP04",
            layer="Schema",
            field_path="courses." + category,
            message="Required course category missing",
            expected="Course category must exist",
            actual=None
        ))

    for category in sorted(actual - expected):

        errors.append(Violation(
            rule_id="SP05",
            layer="Schema",
            field_path="courses." + category,
            message="Unapproved course category",
            expected="Approved course categories only",
            actual=category
        ))

    return errors

import math

from error_report import Violation


TOLERANCE = 0.000001

COURSE_CATEGORIES = (
    "public compulsory course(Moral Cultivation)",
    "public compulsory course(Foreign Language)",
    "Basic course(Mathematics and Science)",
    "Basic course(Major related)",
    "Advanced course(Major related)",
    "Experiments and Practice"
)


def is_number(value):

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def issue(rule, path, message, expected, actual):

    return Violation(
        rule_id=rule.rule_id,
        layer=rule.layer,
        field_path=path,
        message=message,
        expected=expected,
        actual=actual
    )


def course_sections(document, context):

    courses = document.get("courses")

    profile = context.get("profile")

    categories = (
        profile.course_categories
        if profile is not None
        else COURSE_CATEGORIES
    )

    for category in categories:

        section = (
            courses.get(category)
            if isinstance(courses, dict)
            else None
        )

        yield "courses." + category, section


def check_r01(document, rule, context):

    errors = []

    for path, section in course_sections(document, context):

        value = (
            section.get("secScore")
            if isinstance(section, dict)
            else None
        )

        if not is_number(value):

            errors.append(issue(
                rule,
                path + ".secScore",
                "Section score must be numeric",
                "Finite numeric value",
                value
            ))

    return errors


def check_r02(document, rule, context):

    if "club" not in document:

        return [issue(
            rule,
            "club",
            "Required field is missing",
            "Field must exist",
            None
        )]

    return []


def check_r03(document, rule, context):

    errors = []

    for path, section in course_sections(document, context):

        scores = (
            section.get("scores")
            if isinstance(section, dict)
            else None
        )

        if not isinstance(scores, list) or not scores:

            errors.append(issue(
                rule,
                path + ".scores",
                "Invalid score array",
                "Non-empty numeric array",
                scores
            ))

            continue

        for index, score in enumerate(scores):

            if not is_number(score) or not 0 <= score <= 100:

                errors.append(issue(
                    rule,
                    f"{path}.scores[{index}]",
                    "Score outside valid domain",
                    "Numeric value between 0 and 100",
                    score
                ))

    return errors


def check_r04(document, rule, context):

    errors = []

    for path, section in course_sections(document, context):

        if not isinstance(section, dict):
            continue

        scores = section.get("scores")
        credits = section.get("credits")
        actual = section.get("secScore")

        if not isinstance(scores, list):
            continue

        if not isinstance(credits, list):
            continue

        if not scores or len(scores) != len(credits):
            continue

        if not all(is_number(x) for x in scores + credits):
            continue

        if not is_number(actual):
            continue

        total_credits = sum(credits)

        if total_credits <= 0:
            continue

        expected = sum(
            score * credit
            for score, credit in zip(scores, credits)
        ) / total_credits

        if not math.isclose(
            actual,
            expected,
            rel_tol=0,
            abs_tol=TOLERANCE
        ):

            errors.append(issue(
                rule,
                path + ".secScore",
                "Incorrect weighted average",
                expected,
                actual
            ))

    return errors


def check_r05(document, rule, context):

    student_id = document.get("studentId")

    if not isinstance(student_id, str):
        return []

    if context["id_exists"](student_id):

        return [issue(
            rule,
            "studentId",
            "Duplicate student identifier",
            "Unique student ID",
            student_id
        )]

    return []


def check_r06(document, rule, context):

    errors = []

    for path, section in course_sections(document, context):

        credits = (
            section.get("credits")
            if isinstance(section, dict)
            else None
        )

        if not isinstance(credits, list) or not credits:

            errors.append(issue(
                rule,
                path + ".credits",
                "Invalid credit array",
                "Non-empty numeric array",
                credits
            ))

            continue

        for index, credit in enumerate(credits):

            if not is_number(credit) or credit <= 0:

                errors.append(issue(
                    rule,
                    f"{path}.credits[{index}]",
                    "Credit must be positive",
                    "Numeric value greater than zero",
                    credit
                ))

    return errors


def check_r07(document, rule, context):

    errors = []

    for path, section in course_sections(document, context):

        if not isinstance(section, dict):

            errors.append(issue(
                rule,
                path,
                "Course section missing or malformed",
                "Course object",
                section
            ))

            continue

        scores = section.get("scores")
        credits = section.get("credits")
        names = section.get("courseNames")

        arrays = [scores, credits, names]

        if not all(isinstance(x, list) for x in arrays):

            errors.append(issue(
                rule,
                path,
                "Related fields must be arrays",
                "scores, credits and courseNames arrays",
                arrays
            ))

            continue

        lengths = [len(x) for x in arrays]

        if len(set(lengths)) != 1 or lengths[0] == 0:

            errors.append(issue(
                rule,
                path,
                "Related array lengths do not match",
                "Equal non-zero array lengths",
                lengths
            ))

        if not all(isinstance(x, str) for x in names):

            errors.append(issue(
                rule,
                path + ".courseNames",
                "Invalid course name type",
                "Array of strings",
                names
            ))

    return errors


def check_r09(document, rule, context):

    value = document.get("studentId")

    if not isinstance(value, str):

        return [issue(
            rule,
            "studentId",
            "Invalid student ID type",
            "String",
            value
        )]

    return []


def check_r10(document, rule, context):

    if "club" not in document:
        return []

    value = document["club"]

    if (
        not isinstance(value, list)
        or not all(isinstance(x, str) for x in value)
    ):

        return [issue(
            rule,
            "club",
            "Invalid club data type",
            "Array of strings",
            value
        )]

    return []


RULE_HANDLERS = {
    "R01": check_r01,
    "R02": check_r02,
    "R03": check_r03,
    "R04": check_r04,
    "R05": check_r05,
    "R06": check_r06,
    "R07": check_r07,
    "R09": check_r09,
    "R10": check_r10
}



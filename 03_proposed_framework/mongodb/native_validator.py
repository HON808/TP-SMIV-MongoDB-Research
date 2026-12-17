COURSE_CATEGORIES = [
    "public compulsory course(Moral Cultivation)",
    "public compulsory course(Foreign Language)",
    "Basic course(Mathematics and Science)",
    "Basic course(Major related)",
    "Advanced course(Major related)",
    "Experiments and Practice"
]

NUMERIC_TYPES = ["int", "long", "double", "decimal"]

TOLERANCE = 0.000001


def build_course_schema():

    return {
        "bsonType": "object",
        "required": [
            "scores",
            "courseNames",
            "credits",
            "secScore"
        ],
        "properties": {
            "scores": {
                "bsonType": "array",
                "minItems": 1,
                "items": {
                    "bsonType": NUMERIC_TYPES,
                    "minimum": 0,
                    "maximum": 100
                }
            },
            "courseNames": {
                "bsonType": "array",
                "minItems": 1,
                "items": {
                    "bsonType": "string"
                }
            },
            "credits": {
                "bsonType": "array",
                "minItems": 1,
                "items": {
                    "bsonType": NUMERIC_TYPES,
                    "minimum": 0,
                    "exclusiveMinimum": True
                }
            },
            "secScore": {
                "bsonType": NUMERIC_TYPES
            }
        }
    }


def build_json_schema():

    return {
        "bsonType": "object",
        "required": [
            "studentId",
            "club",
            "courses"
        ],
        "properties": {
            "studentId": {
                "bsonType": "string"
            },
            "club": {
                "bsonType": "array",
                "items": {
                    "bsonType": "string"
                }
            },
            "courses": {
                "bsonType": "object",
                "required": COURSE_CATEGORIES,
                "properties": {
                    category: build_course_schema()
                    for category in COURSE_CATEGORIES
                }
            }
        }
    }


def build_semantic_rule(category):

    prefix = "$courses." + category

    scores = prefix + ".scores"
    credits = prefix + ".credits"
    names = prefix + ".courseNames"
    sec_score = prefix + ".secScore"

    valid_types = {
        "$and": [
            {"$isArray": scores},
            {"$isArray": credits},
            {"$isArray": names},
            {"$isNumber": sec_score}
        ]
    }

    valid_lengths = {
        "$and": [
            {"$gt": [{"$size": scores}, 0]},
            {"$eq": [
                {"$size": scores},
                {"$size": credits}
            ]},
            {"$eq": [
                {"$size": scores},
                {"$size": names}
            ]}
        ]
    }

    numeric_arrays = {
        "$and": [
            {
                "$allElementsTrue": [{
                    "$map": {
                        "input": scores,
                        "as": "score",
                        "in": {"$isNumber": "$$score"}
                    }
                }]
            },
            {
                "$allElementsTrue": [{
                    "$map": {
                        "input": credits,
                        "as": "credit",
                        "in": {"$isNumber": "$$credit"}
                    }
                }]
            }
        ]
    }

    weighted_sum = {
        "$sum": {
            "$map": {
                "input": {
                    "$zip": {
                        "inputs": [scores, credits]
                    }
                },
                "as": "pair",
                "in": {
                    "$multiply": [
                        {"$arrayElemAt": ["$$pair", 0]},
                        {"$arrayElemAt": ["$$pair", 1]}
                    ]
                }
            }
        }
    }

    total_credits = {"$sum": credits}

    weighted_average = {
        "$divide": [
            weighted_sum,
            total_credits
        ]
    }

    correct_score = {
        "$lte": [
            {
                "$abs": {
                    "$subtract": [
                        sec_score,
                        weighted_average
                    ]
                }
            },
            TOLERANCE
        ]
    }

    return {
        "$cond": [
            valid_types,
            {
                "$cond": [
                    valid_lengths,
                    {
                        "$cond": [
                            numeric_arrays,
                            {
                                "$cond": [
                                    {"$gt": [total_credits, 0]},
                                    correct_score,
                                    False
                                ]
                            },
                            False
                        ]
                    },
                    False
                ]
            },
            False
        ]
    }


def build_native_validator():

    return {
        "$and": [
            {
                "$jsonSchema": build_json_schema()
            },
            {
                "$expr": {
                    "$and": [
                        build_semantic_rule(category)
                        for category in COURSE_CATEGORIES
                    ]
                }
            }
        ]
    }

from pymongo import MongoClient, ASCENDING
from native_validator import build_native_validator

MONGO_URI = "mongodb://127.0.0.1:27017"

DATABASE_NAME = "tp_smiv_research"

COLLECTION_NAME = "students_native"

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

try:

    client.admin.command("ping")

    db = client[DATABASE_NAME]

    validator = build_native_validator()

    if COLLECTION_NAME not in db.list_collection_names():

        db.create_collection(
            COLLECTION_NAME,
            validator=validator,
            validationLevel="strict",
            validationAction="error"
        )

        print("Collection created successfully")

    else:

        db.command({
            "collMod": COLLECTION_NAME,
            "validator": validator,
            "validationLevel": "strict",
            "validationAction": "error"
        })

        print("Existing collection validator updated")

    collection = db[COLLECTION_NAME]

    collection.create_index(
        [("studentId", ASCENDING)],
        unique=True,
        name="unique_student_id"
    )

    print("Unique student ID index created")
    print("Database:", DATABASE_NAME)
    print("Collection:", COLLECTION_NAME)
    print("Validation level: strict")
    print("Validation action: error")

    print("\nAvailable indexes:")

    for index in collection.list_indexes():
        print(index)

    print("\nNative MongoDB setup completed")

finally:

    client.close()

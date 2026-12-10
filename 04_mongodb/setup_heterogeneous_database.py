from pymongo import MongoClient, ASCENDING

from heterogeneous_native_validator import (
    build_heterogeneous_validator,
    POLICY_VERSION
)

MONGO_URI = "mongodb://127.0.0.1:27017"

DATABASE_NAME = "tp_smiv_research"

COLLECTION_NAME = "students_heterogeneous"


def create_heterogeneous_collection(db, name):

    collection = db.create_collection(
        name,
        validator=build_heterogeneous_validator(),
        validationLevel="strict",
        validationAction="error"
    )

    collection.create_index(
        [("studentId", ASCENDING)],
        unique=True,
        name="unique_student_id"
    )

    return collection


def main():

    with MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=5000
    ) as client:

        client.admin.command("ping")

        db = client[DATABASE_NAME]

        print("MongoDB connection successful")

        print(
            "MongoDB version:",
            client.server_info()["version"]
        )

        if COLLECTION_NAME in db.list_collection_names():

            raise RuntimeError(
                "Collection already exists. "
                "Existing collection was not modified."
            )

        collection = create_heterogeneous_collection(
            db,
            COLLECTION_NAME
        )

        print("Collection created successfully")
        print("Database:", DATABASE_NAME)
        print("Collection:", COLLECTION_NAME)
        print("Validation level: strict")
        print("Validation action: error")
        print("Policy:", POLICY_VERSION)

        print("\nIndexes:")

        for index in collection.list_indexes():

            print(index)

        print("\nCollection setup completed")


if __name__ == "__main__":

    main()

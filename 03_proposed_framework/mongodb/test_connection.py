from pymongo import MongoClient
import pymongo

MONGO_URI = "mongodb://127.0.0.1:27017"

client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

try:
    client.admin.command("ping")

    print("MongoDB connection successful")
    print("MongoDB version:", client.server_info()["version"])
    print("PyMongo version:", pymongo.version)
    print("Available databases:", client.list_database_names())

finally:
    client.close()

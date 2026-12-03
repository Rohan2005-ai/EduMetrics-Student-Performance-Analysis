from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# MongoDB connection URL
MONGO_URI = "mongodb://localhost:27017/"

# Establish MongoDB connection
client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# Access the project database
db = client["StudentPerformanceDB"]

# Access database collections
students_collection = db["Students"]
marks_collection = db["Marks"]
attendance_collection = db["Attendance"]


# Function to test database connection
def test_connection():
    try:
        client.admin.command("ping")

        print("MongoDB Connected Successfully!")
        print("Database:", db.name)
        print("Students Collection:", students_collection.name)
        print("Marks Collection:", marks_collection.name)
        print("Attendance Collection:", attendance_collection.name)

    except ConnectionFailure as e:
        print("MongoDB Connection Failed:", e)
        raise


# Execute connection test
if __name__ == "__main__":
    test_connection()
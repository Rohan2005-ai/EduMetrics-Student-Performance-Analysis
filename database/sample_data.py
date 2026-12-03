
import random
from database.db_connection import students_collection

# Sample student information
first_names = [
    "Rahul", "Arjun", "Rohan", "Vikram", "Kiran",
    "Priya", "Ananya", "Sneha", "Divya", "Pooja",
    "Amit", "Sanjay", "Neha", "Kavya", "Aditya"
]

last_names = [
    "Sharma", "Verma", "Patel", "Reddy", "Kumar",
    "Singh", "Gupta", "Rao", "Shetty", "Mehta"
]

departments = [
    "Computer Science",
    "Information Science",
    "Electronics",
    "Mechanical",
    "Civil"
]

genders = ["Male", "Female"]

# Generate student records
students = []

for i in range(1, 101):

    first_name = random.choice(first_names)
    last_name = random.choice(last_names)

    student = {
        "student_id": f"STU{i:03d}",
        "name": f"{first_name} {last_name}",
        "age": random.randint(18, 24),
        "gender": random.choice(genders),
        "department": random.choice(departments),
        "semester": random.randint(1, 8),
        "email": f"student{i}@example.com"
    }

    students.append(student)

# Insert records into MongoDB
try:
    if students_collection.count_documents({}) == 0:

        result = students_collection.insert_many(students)

        print("Student Records Inserted Successfully!")
        print("Total Records Inserted:", len(result.inserted_ids))

    else:
        print("Student records already exist.")
        print("Current Total Records:",
              students_collection.count_documents({}))

except Exception as e:
    print("Error inserting student records:", e)

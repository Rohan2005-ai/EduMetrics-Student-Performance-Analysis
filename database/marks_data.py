
import random
from database.db_connection import students_collection, marks_collection

# Subjects offered to students
subjects = [
    "Java Programming",
    "Database Management Systems",
    "Computer Networks",
    "Software Engineering",
    "Data Structures"
]

# Generate marks for each student
marks_records = []

students = list(students_collection.find({}, {"student_id": 1}))

for student in students:

    student_id = student["student_id"]

    for subject in subjects:

        internal_marks = random.randint(15, 40)
        external_marks = random.randint(20, 60)

        total_marks = internal_marks + external_marks

        if total_marks >= 85:
            grade = "A"
        elif total_marks >= 70:
            grade = "B"
        elif total_marks >= 55:
            grade = "C"
        elif total_marks >= 40:
            grade = "D"
        else:
            grade = "F"

        result = "Pass" if total_marks >= 40 else "Fail"

        record = {
            "student_id": student_id,
            "subject": subject,
            "internal_marks": internal_marks,
            "external_marks": external_marks,
            "total_marks": total_marks,
            "grade": grade,
            "result": result
        }

        marks_records.append(record)

# Insert records into MongoDB
try:
    if marks_collection.count_documents({}) == 0:

        if marks_records:
            marks_collection.insert_many(marks_records)

            print("Student Marks Inserted Successfully!")
            print("Total Marks Records:", len(marks_records))
        else:
            print("No students found. Generate student records first.")

    else:
        print("Marks records already exist.")
        print("Current Total Records:",
              marks_collection.count_documents({}))

except Exception as e:
    print("Error inserting marks:", e)

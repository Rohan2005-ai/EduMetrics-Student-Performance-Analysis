
import random
from database.db_connection import students_collection, attendance_collection

# Subjects
subjects = [
    "Java Programming",
    "Database Management Systems",
    "Computer Networks",
    "Software Engineering",
    "Data Structures"
]

# Generate attendance records
attendance_records = []

students = list(students_collection.find({}, {"student_id": 1}))

for student in students:

    student_id = student["student_id"]

    for subject in subjects:

        total_classes = 60
        classes_attended = random.randint(35, 60)

        attendance_percentage = round(
            (classes_attended / total_classes) * 100, 2
        )

        status = (
            "Eligible"
            if attendance_percentage >= 75
            else "Not Eligible"
        )

        record = {
            "student_id": student_id,
            "subject": subject,
            "total_classes": total_classes,
            "classes_attended": classes_attended,
            "attendance_percentage": attendance_percentage,
            "status": status
        }

        attendance_records.append(record)

# Insert records into MongoDB
try:

    if attendance_collection.count_documents({}) == 0:

        if attendance_records:

            result = attendance_collection.insert_many(
                attendance_records
            )

            print("Attendance Records Inserted Successfully!")
            print("Total Attendance Records:", len(result.inserted_ids))

        else:
            print("No students found. Generate student records first.")

    else:
        print("Attendance records already exist.")
        print(
            "Current Total Records:",
            attendance_collection.count_documents({})
        )

except Exception as e:
    print("Error inserting attendance records:", e)

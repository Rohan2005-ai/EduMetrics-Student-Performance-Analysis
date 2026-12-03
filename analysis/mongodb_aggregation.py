
from database.db_connection import (
    students_collection,
    marks_collection
)

print("\n========== MONGODB AGGREGATION ANALYSIS ==========")


# 1. TOP 10 STUDENTS
print("\n1. TOP 10 STUDENTS")

top_students_pipeline = [
    {
        "$group": {
            "_id": "$student_id",
            "average_marks": {"$avg": "$total_marks"}
        }
    },
    {
        "$sort": {"average_marks": -1}
    },
    {
        "$limit": 10
    },
    {
        "$lookup": {
            "from": "Students",
            "localField": "_id",
            "foreignField": "student_id",
            "as": "student_details"
        }
    },
    {
        "$unwind": "$student_details"
    },
    {
        "$project": {
            "_id": 0,
            "student_id": "$_id",
            "name": "$student_details.name",
            "department": "$student_details.department",
            "average_marks": {"$round": ["$average_marks", 2]}
        }
    }
]

top_students = list(
    marks_collection.aggregate(top_students_pipeline)
)

for student in top_students:
    print(student)


# 2. DEPARTMENT-WISE PERFORMANCE
print("\n2. DEPARTMENT-WISE PERFORMANCE")

department_pipeline = [
    {
        "$lookup": {
            "from": "Students",
            "localField": "student_id",
            "foreignField": "student_id",
            "as": "student_details"
        }
    },
    {
        "$unwind": "$student_details"
    },
    {
        "$group": {
            "_id": "$student_details.department",
            "average_marks": {"$avg": "$total_marks"}
        }
    },
    {
        "$sort": {"average_marks": -1}
    },
    {
        "$project": {
            "_id": 0,
            "department": "$_id",
            "average_marks": {"$round": ["$average_marks", 2]}
        }
    }
]

department_results = list(
    marks_collection.aggregate(department_pipeline)
)

for department in department_results:
    print(department)


# 3. SUBJECT-WISE PERFORMANCE
print("\n3. SUBJECT-WISE PERFORMANCE")

subject_pipeline = [
    {
        "$group": {
            "_id": "$subject",
            "average_marks": {"$avg": "$total_marks"},
            "highest_marks": {"$max": "$total_marks"},
            "lowest_marks": {"$min": "$total_marks"}
        }
    },
    {
        "$sort": {"average_marks": -1}
    },
    {
        "$project": {
            "_id": 0,
            "subject": "$_id",
            "average_marks": {"$round": ["$average_marks", 2]},
            "highest_marks": 1,
            "lowest_marks": 1
        }
    }
]

subject_results = list(
    marks_collection.aggregate(subject_pipeline)
)

for subject in subject_results:
    print(subject)


print("\n========== AGGREGATION COMPLETED ==========")


import pandas as pd

from database.db_connection import (
    students_collection,
    marks_collection,
    attendance_collection
)

# Fetch data from MongoDB
students = list(students_collection.find({}, {"_id": 0}))
marks = list(marks_collection.find({}, {"_id": 0}))
attendance = list(attendance_collection.find({}, {"_id": 0}))

# Convert into DataFrames
students_df = pd.DataFrame(students)
marks_df = pd.DataFrame(marks)
attendance_df = pd.DataFrame(attendance)

print("\n========== ADVANCED PERFORMANCE ANALYSIS ==========")


# 1. TOP 10 STUDENTS
print("\n1. TOP 10 STUDENTS")

student_avg = marks_df.groupby("student_id")[
    "total_marks"
].mean().reset_index()

student_avg = student_avg.merge(
    students_df[["student_id", "name", "department"]],
    on="student_id"
)

top_10 = student_avg.sort_values(
    by="total_marks",
    ascending=False
).head(10)

print(top_10.to_string(index=False))


# 2. DEPARTMENT-WISE PERFORMANCE
print("\n2. DEPARTMENT-WISE PERFORMANCE")

department_performance = student_avg.groupby(
    "department"
)["total_marks"].mean().reset_index()

print(department_performance.to_string(index=False))


# 3. SUBJECT FAILURE ANALYSIS
print("\n3. SUBJECT FAILURE ANALYSIS")

subject_failures = marks_df[
    marks_df["result"] == "Fail"
].groupby("subject").size().reset_index(name="failed_students")

print(subject_failures.to_string(index=False))


# 4. ATTENDANCE VS ACADEMIC PERFORMANCE
print("\n4. ATTENDANCE VS ACADEMIC PERFORMANCE")

average_marks = marks_df.groupby(
    "student_id"
)["total_marks"].mean().reset_index()

average_attendance = attendance_df.groupby(
    "student_id"
)["attendance_percentage"].mean().reset_index()

comparison = average_marks.merge(
    average_attendance,
    on="student_id"
)

correlation = comparison[
    ["total_marks", "attendance_percentage"]
].corr().iloc[0, 1]

print("Attendance and Marks Correlation:", round(correlation, 3))


# 5. AT-RISK STUDENT IDENTIFICATION
print("\n5. AT-RISK STUDENTS")

risk_analysis = comparison.merge(
    students_df[["student_id", "name", "department"]],
    on="student_id"
)

at_risk = risk_analysis[
    (risk_analysis["total_marks"] < 50) |
    (risk_analysis["attendance_percentage"] < 75)
]

print("Total At-Risk Students:", len(at_risk))

print(
    at_risk[
        ["student_id", "name", "total_marks",
         "attendance_percentage"]
    ].to_string(index=False)
)


print("\n========== ADVANCED ANALYSIS COMPLETED ==========")

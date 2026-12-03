
import pandas as pd
from database.db_connection import (
    students_collection,
    marks_collection,
    attendance_collection
)


# Fetch student data from MongoDB
students = list(students_collection.find({}, {"_id": 0}))

# Fetch marks data
marks = list(marks_collection.find({}, {"_id": 0}))

# Fetch attendance data
attendance = list(attendance_collection.find({}, {"_id": 0}))


# Convert MongoDB records into Pandas DataFrames
students_df = pd.DataFrame(students)
marks_df = pd.DataFrame(marks)
attendance_df = pd.DataFrame(attendance)


# 1. Total Number of Students
print("\n========== STUDENT PERFORMANCE ANALYSIS ==========")

print("\n1. TOTAL STUDENTS")
print("Total Students:", len(students_df))


# 2. Overall Average Marks
print("\n2. OVERALL AVERAGE MARKS")

overall_average = marks_df["total_marks"].mean()

print("Average Marks:", round(overall_average, 2))


# 3. Highest Scoring Student
print("\n3. TOP PERFORMING STUDENT")

student_performance = marks_df.groupby("student_id")[
    "total_marks"
].mean().reset_index()

topper = student_performance.sort_values(
    by="total_marks",
    ascending=False
).iloc[0]

print("Student ID:", topper["student_id"])
print("Average Marks:", round(topper["total_marks"], 2))


# 4. Subject-wise Average Marks
print("\n4. SUBJECT-WISE PERFORMANCE")

subject_analysis = marks_df.groupby("subject")[
    "total_marks"
].mean().reset_index()

print(subject_analysis.to_string(index=False))


# 5. Pass Percentage
print("\n5. OVERALL PASS PERCENTAGE")

total_records = len(marks_df)

passed_records = len(
    marks_df[marks_df["result"] == "Pass"]
)

pass_percentage = (passed_records / total_records) * 100

print("Passed Records:", passed_records)
print("Total Records:", total_records)
print("Pass Percentage:", round(pass_percentage, 2), "%")


# 6. Attendance Analysis
print("\n6. ATTENDANCE ANALYSIS")

average_attendance = attendance_df[
    "attendance_percentage"
].mean()

print("Average Attendance:", round(average_attendance, 2), "%")


# 7. Grade Distribution
print("\n7. GRADE DISTRIBUTION")

grade_distribution = marks_df["grade"].value_counts()

print(grade_distribution.to_string())


print("\n========== ANALYSIS COMPLETED ==========")

from flask import Flask, render_template, jsonify, send_file, request
from pymongo import MongoClient
from collections import Counter, defaultdict
import statistics
from io import BytesIO, StringIO
import csv
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

app = Flask(__name__)

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")

db = client["StudentPerformanceDB"]

students_collection = db["Students"]
marks_collection = db["Marks"]
attendance_collection = db["Attendance"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/dashboard")
def dashboard():

    # Fetch records from MongoDB
    students = list(students_collection.find({}, {"_id": 0}))
    marks = list(marks_collection.find({}, {"_id": 0}))
    attendance = list(attendance_collection.find({}, {"_id": 0}))

    # Student lookup
    student_details = {
        s["student_id"]: s for s in students
    }

    # Group marks by student
    student_marks = defaultdict(list)

    for record in marks:
        student_marks[record["student_id"]].append(record)

    # Group attendance by student
    student_attendance = defaultdict(list)

    for record in attendance:
        student_attendance[record["student_id"]].append(record)

    # Calculate student averages
    student_summary = []

    for student in students:

        sid = student["student_id"]

        student_records = student_marks[sid]

        if not student_records:
            continue

        average_marks = statistics.mean(
            r["total_marks"] for r in student_records
        )

        attendance_records = student_attendance[sid]

        average_attendance = (
            statistics.mean(
                r["attendance_percentage"]
                for r in attendance_records
            )
            if attendance_records else 0
        )

                # Calculate overall grade
        if average_marks >= 85:
            overall_grade = "A"
        elif average_marks >= 70:
            overall_grade = "B"
        elif average_marks >= 55:
            overall_grade = "C"
        elif average_marks >= 40:
            overall_grade = "D"
        else:
            overall_grade = "F"

        # Identify failed subjects
        failed_subjects = [
            record for record in student_records
            if record.get("result") == "Fail"
        ]

        # Determine performance status
        if failed_subjects or average_attendance < 75:
            performance_status = "At Risk"
        else:
            performance_status = "On Track"

        student_summary.append({
            "student_id": sid,
            "name": student["name"],
            "department": student["department"],
            "semester": student.get("semester", ""),
            "average_marks": round(average_marks, 2),
            "attendance_percentage": round(
                average_attendance, 2
            ),
            "overall_grade": overall_grade,
            "performance_status": performance_status
        })

    # ==========================================
    #  ADDITIONAL PERFORMANCE SUMMARY STATISTICS
    # ==========================================

    # Highest performing student
    highest_student = (
        max(student_summary, key=lambda x: x["average_marks"])
        if student_summary else None
    )

    # Lowest performing student
    lowest_student = (
        min(student_summary, key=lambda x: x["average_marks"])
        if student_summary else None
    )

    # Count students based on performance status
    on_track_count = sum(
        1 for student in student_summary
        if student["performance_status"] == "On Track"
    )

    at_risk_count = sum(
        1 for student in student_summary
        if student["performance_status"] == "At Risk"
    )
    # 1. Overall Statistics
    total_students = len(students)

    overall_average = (
        statistics.mean(r["total_marks"] for r in marks)
        if marks else 0
    )

    passed_records = sum(
        1 for r in marks if r["result"] == "Pass"
    )

    pass_percentage = (
        (passed_records / len(marks)) * 100
        if marks else 0
    )

    average_attendance = (
        statistics.mean(
            r["attendance_percentage"]
            for r in attendance
        )
        if attendance else 0
    )

    # 2. Top 10 Students
    top_students = sorted(
        student_summary,
        key=lambda x: x["average_marks"],
        reverse=True
    )[:10]

    # 3. Department-wise Performance
    department_data = defaultdict(list)

    for student in student_summary:
        department_data[
            student["department"]
        ].append(student["average_marks"])

    department_performance = {
        department: round(statistics.mean(values), 2)
        for department, values in department_data.items()
    }

    # ==========================================
    # SEMESTER-WISE PERFORMANCE ANALYSIS
    # ==========================================

    semester_data = defaultdict(list)

    for student in student_summary:

        semester = student.get("semester", "")

        if semester != "":
            semester_data[semester].append(
                student["average_marks"]
            )

    semester_performance = {
        str(semester): round(
            statistics.mean(values), 2
        )
        for semester, values in semester_data.items()
    }
    # 4. Subject-wise Performance
    subject_data = defaultdict(list)

    for record in marks:
        subject_data[
            record["subject"]
        ].append(record["total_marks"])

    subject_performance = {
        subject: round(statistics.mean(values), 2)
        for subject, values in subject_data.items()
    }

    # 5. Grade Distribution
    grade_distribution = dict(
        Counter(r["grade"] for r in marks)
    )

    # 6. At-Risk Students
    at_risk_students = [
        student for student in student_summary
        if student["attendance_percentage"] < 75
    ]

    # 7. Subject Failure Analysis
    failure_data = defaultdict(int)

    for record in marks:

        if record["result"] == "Fail":
            failure_data[record["subject"]] += 1

    # 8. Attendance vs Academic Performance
    marks_values = []
    attendance_values = []

    for student in student_summary:
        marks_values.append(student["average_marks"])
        attendance_values.append(
            student["attendance_percentage"]
        )

    correlation = 0

    if len(marks_values) > 1:
        try:
            correlation = statistics.correlation(
                marks_values,
                attendance_values
            )
        except statistics.StatisticsError:
            correlation = 0

    # 9. Complete Student Table
    student_table = sorted(
        student_summary,
        key=lambda x: x["average_marks"],
        reverse=True
    )

    # Final Dashboard Data
    dashboard_data = {

        "total_students": total_students,

        "overall_average": round(overall_average, 2),

        "pass_percentage": round(pass_percentage, 2),

        "average_attendance": round(
            average_attendance, 2
        ),
        "highest_student": highest_student,

        "lowest_student": lowest_student,

        "on_track_count": on_track_count,

        "at_risk_count": at_risk_count,

        "top_students": top_students,

        "department_performance": department_performance,

        "semester_performance": semester_performance,

        "subject_performance": subject_performance,

        "grade_distribution": grade_distribution,

        "at_risk_students": at_risk_students,

        "failure_analysis": dict(failure_data),

        "correlation": round(correlation, 2),

        "student_table": student_table
    }

    return jsonify(dashboard_data)


# ==========================================
# ATTENDANCE API
# ==========================================

@app.route("/api/attendance", methods=["GET"])
def get_attendance():

    attendance = list(
        attendance_collection.find(
            {},
            {"_id": 0}
        ).sort("student_id", 1)
    )

    return jsonify({
        "attendance": attendance
    })

# ==========================================
# INDIVIDUAL STUDENT PERFORMANCE API
# ==========================================

@app.route("/api/student/<student_id>", methods=["GET"])
def get_student_performance(student_id):

    # Fetch student details
    student = students_collection.find_one(
        {"student_id": student_id},
        {"_id": 0}
    )

    if not student:
        return jsonify({
            "error": "Student not found"
        }), 404

    # Fetch student's marks
    marks = list(
        marks_collection.find(
            {"student_id": student_id},
            {"_id": 0}
        ).sort("subject", 1)
    )

    # Fetch student's attendance
    attendance = list(
        attendance_collection.find(
            {"student_id": student_id},
            {"_id": 0}
        ).sort("subject", 1)
    )

    # Calculate overall average marks
    if marks:
        average_marks = sum(
            record["total_marks"] for record in marks
        ) / len(marks)
    else:
        average_marks = 0

    # Calculate average attendance
    if attendance:
        average_attendance = sum(
            record["attendance_percentage"]
            for record in attendance
        ) / len(attendance)
    else:
        average_attendance = 0

    # Determine overall grade
    if average_marks >= 85:
        overall_grade = "A"
    elif average_marks >= 70:
        overall_grade = "B"
    elif average_marks >= 55:
        overall_grade = "C"
    elif average_marks >= 40:
        overall_grade = "D"
    else:
        overall_grade = "F"

    # Identify academic risk
    failed_subjects = [
        record for record in marks
        if record.get("result") == "Fail"
    ]

    if failed_subjects or average_attendance < 75:
        performance_status = "At Risk"
    else:
        performance_status = "On Track"

    # Final student performance data
    student_report = {
        "student": student,
        "marks": marks,
        "attendance": attendance,
        "average_marks": round(average_marks, 2),
        "average_attendance": round(average_attendance, 2),
        "overall_grade": overall_grade,
        "performance_status": performance_status,
        "failed_subjects": len(failed_subjects)
    }

    return jsonify(student_report)

# ==========================================
# INDIVIDUAL STUDENT PDF REPORT GENERATION
# ==========================================

@app.route("/api/student/<student_id>/report", methods=["GET"])
def generate_student_report(student_id):

    # Fetch student details
    student = students_collection.find_one(
        {"student_id": student_id},
        {"_id": 0}
    )

    if not student:
        return jsonify({"error": "Student not found"}), 404

    # Fetch marks and attendance
    marks = list(
        marks_collection.find(
            {"student_id": student_id},
            {"_id": 0}
        ).sort("subject", 1)
    )

    attendance = list(
        attendance_collection.find(
            {"student_id": student_id},
            {"_id": 0}
        ).sort("subject", 1)
    )

    # Calculate academic averages
    average_marks = (
        sum(record["total_marks"] for record in marks) / len(marks)
        if marks else 0
    )

    average_attendance = (
        sum(record["attendance_percentage"] for record in attendance)
        / len(attendance)
        if attendance else 0
    )

    # Determine overall grade
    if average_marks >= 85:
        overall_grade = "A"
    elif average_marks >= 70:
        overall_grade = "B"
    elif average_marks >= 55:
        overall_grade = "C"
    elif average_marks >= 40:
        overall_grade = "D"
    else:
        overall_grade = "F"

    failed_subjects = sum(
        1 for record in marks
        if record.get("result") == "Fail"
    )

    performance_status = (
        "At Risk"
        if failed_subjects > 0 or average_attendance < 75
        else "On Track"
    )

    # Create PDF in memory
    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    elements = []

    # Report Title
    elements.append(
        Paragraph(
            "STUDENT PERFORMANCE REPORT",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 15))

    elements.append(
        Paragraph(
            "EduMetrics - Student Performance Analysis System",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 20))

    # Student Information
    elements.append(
        Paragraph("1. Student Information", styles["Heading2"])
    )

    student_data = [
        ["Student ID", student.get("student_id", "-")],
        ["Name", student.get("name", "-")],
        ["Department", student.get("department", "-")],
        ["Semester", str(student.get("semester", "-"))]
    ]

    student_table = Table(
        student_data,
        colWidths=[55 * mm, 100 * mm]
    )

    student_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    elements.append(student_table)

    elements.append(Spacer(1, 20))

    # Academic Overview
    elements.append(
        Paragraph("2. Academic Overview", styles["Heading2"])
    )

    overview_data = [
        ["Metric", "Result"],
        ["Average Marks", f"{average_marks:.2f}"],
        ["Average Attendance", f"{average_attendance:.2f}%"],
        ["Overall Grade", overall_grade],
        ["Academic Status", performance_status],
        ["Failed Subjects", str(failed_subjects)]
    ]

    overview_table = Table(
        overview_data,
        colWidths=[75 * mm, 80 * mm]
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
    ]))

    elements.append(overview_table)

    elements.append(Spacer(1, 20))

    # Subject-wise Marks
    elements.append(
        Paragraph("3. Subject-wise Marks", styles["Heading2"])
    )

    marks_data = [
        [
            "Subject",
            "Internal",
            "External",
            "Total",
            "Grade",
            "Result"
        ]
    ]

    for record in marks:
        marks_data.append([
            record.get("subject", "-"),
            str(record.get("internal_marks", "-")),
            str(record.get("external_marks", "-")),
            str(record.get("total_marks", "-")),
            str(record.get("grade", "-")),
            str(record.get("result", "-"))
        ])

    marks_table = Table(
        marks_data,
        repeatRows=1
    )

    marks_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(marks_table)

    elements.append(Spacer(1, 20))

    # Attendance Analysis
    elements.append(
        Paragraph("4. Subject-wise Attendance", styles["Heading2"])
    )

    attendance_data = [
        [
            "Subject",
            "Total Classes",
            "Attended",
            "Percentage",
            "Status"
        ]
    ]

    for record in attendance:
        attendance_data.append([
            record.get("subject", "-"),
            str(record.get("total_classes", "-")),
            str(record.get("classes_attended", "-")),
            f"{record.get('attendance_percentage', 0)}%",
            str(record.get("status", "-"))
        ])

    attendance_table = Table(
        attendance_data,
        repeatRows=1
    )

    attendance_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(attendance_table)

    elements.append(Spacer(1, 5))

    elements.append(
        Paragraph(
            "Generated by EduMetrics Student Performance Analysis System",
            styles["Italic"]
        )
    )

    # Generate PDF
    document.build(elements)

    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"{student_id}_Performance_Report.pdf"
    )
# ==========================================
# STUDENT PERFORMANCE COMPARISON API
# ==========================================

@app.route("/api/compare-students", methods=["GET"])
def compare_students():

    student_id_1 = request.args.get("student1")
    student_id_2 = request.args.get("student2")

    # Validate student IDs
    if not student_id_1 or not student_id_2:
        return jsonify({
            "error": "Please provide both student IDs."
        }), 400

    if student_id_1 == student_id_2:
        return jsonify({
            "error": "Please enter two different student IDs."
        }), 400

    comparison_data = []

    for student_id in [student_id_1, student_id_2]:

        # Fetch student details
        student = students_collection.find_one(
            {"student_id": student_id},
            {"_id": 0}
        )

        if not student:
            return jsonify({
                "error": f"Student {student_id} not found."
            }), 404

        # Fetch marks
        marks = list(
            marks_collection.find(
                {"student_id": student_id},
                {"_id": 0}
            ).sort("subject", 1)
        )

        # Fetch attendance
        attendance = list(
            attendance_collection.find(
                {"student_id": student_id},
                {"_id": 0}
            ).sort("subject", 1)
        )

        # Calculate average marks
        average_marks = (
            sum(record["total_marks"] for record in marks) / len(marks)
            if marks else 0
        )

        # Calculate average attendance
        average_attendance = (
            sum(
                record["attendance_percentage"]
                for record in attendance
            ) / len(attendance)
            if attendance else 0
        )

        # Determine overall grade
        if average_marks >= 85:
            overall_grade = "A"
        elif average_marks >= 70:
            overall_grade = "B"
        elif average_marks >= 55:
            overall_grade = "C"
        elif average_marks >= 40:
            overall_grade = "D"
        else:
            overall_grade = "F"

        # Identify failed subjects
        failed_subjects = [
            record for record in marks
            if record.get("result") == "Fail"
        ]

        # Determine performance status
        performance_status = (
            "At Risk"
            if failed_subjects or average_attendance < 75
            else "On Track"
        )

        # Store student comparison details
        comparison_data.append({
            "student": student,
            "average_marks": round(average_marks, 2),
            "average_attendance": round(average_attendance, 2),
            "overall_grade": overall_grade,
            "performance_status": performance_status,
            "failed_subjects": len(failed_subjects),
            "marks": marks,
            "attendance": attendance
        })

    return jsonify({
        "student1": comparison_data[0],
        "student2": comparison_data[1]
    })

# ==========================================
# STUDENT DATA CSV EXPORT
# ==========================================

@app.route("/api/export-students", methods=["GET"])
def export_students_csv():

    # Fetch all student records
    students = list(
        students_collection.find({}, {"_id": 0})
    )

    # Create CSV in memory
    output = StringIO()

    writer = csv.writer(output)

    # CSV column headings
    writer.writerow([
        "Student ID",
        "Name",
        "Department",
        "Semester",
        "Average Marks",
        "Average Attendance",
        "Overall Grade",
        "Performance Status"
    ])

    # Process each student
    for student in students:

        student_id = student["student_id"]

        # Fetch student marks
        marks = list(
            marks_collection.find(
                {"student_id": student_id},
                {"_id": 0}
            )
        )

        # Fetch student attendance
        attendance = list(
            attendance_collection.find(
                {"student_id": student_id},
                {"_id": 0}
            )
        )

        # Calculate average marks
        average_marks = (
            statistics.mean(
                record["total_marks"] for record in marks
            )
            if marks else 0
        )

        # Calculate average attendance
        average_attendance = (
            statistics.mean(
                record["attendance_percentage"]
                for record in attendance
            )
            if attendance else 0
        )

        # Calculate overall grade
        if average_marks >= 85:
            overall_grade = "A"
        elif average_marks >= 70:
            overall_grade = "B"
        elif average_marks >= 55:
            overall_grade = "C"
        elif average_marks >= 40:
            overall_grade = "D"
        else:
            overall_grade = "F"

        # Identify failed subjects
        failed_subjects = [
            record for record in marks
            if record.get("result") == "Fail"
        ]

        # Determine performance status
        if failed_subjects or average_attendance < 75:
            performance_status = "At Risk"
        else:
            performance_status = "On Track"

        # Write student information
        writer.writerow([
            student_id,
            student.get("name", ""),
            student.get("department", ""),
            student.get("semester", ""),
            round(average_marks, 2),
            round(average_attendance, 2),
            overall_grade,
            performance_status
        ])

    # Convert CSV into downloadable file
    csv_data = BytesIO(
        ("\ufeff" + output.getvalue()).encode("utf-8")
    )

    csv_data.seek(0)

    return send_file(
        csv_data,
        mimetype="text/csv",
        as_attachment=True,
        download_name="Student_Performance_Report.csv"
    )

# ==========================================
# COMPLETE DASHBOARD PDF REPORT
# ==========================================

@app.route("/api/export-dashboard-report", methods=["GET"])
def export_dashboard_report():

    # Fetch complete dashboard data
    dashboard_data = dashboard().get_json()

    # Create PDF in memory
    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    styles = getSampleStyleSheet()

    elements = []

    # REPORT TITLE
    elements.append(
        Paragraph(
            "STUDENT PERFORMANCE DASHBOARD REPORT",
            styles["Title"]
        )
    )

    elements.append(Spacer(1, 10))

    elements.append(
        Paragraph(
            "EduMetrics - Student Analytics",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1, 20))

    # ==========================================
    # 1. DASHBOARD OVERVIEW
    # ==========================================

    elements.append(
        Paragraph("1. Dashboard Overview", styles["Heading2"])
    )

    overview_data = [
        ["Metric", "Value"],
        ["Total Students", str(dashboard_data["total_students"])],
        ["Overall Average Marks", str(dashboard_data["overall_average"])],
        ["Pass Percentage", f'{dashboard_data["pass_percentage"]}%'],
        ["Average Attendance", f'{dashboard_data["average_attendance"]}%']
    ]

    overview_table = Table(
        overview_data,
        colWidths=[85 * mm, 75 * mm]
    )

    overview_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(overview_table)

    elements.append(Spacer(1, 20))

    # ==========================================
    # 2. PERFORMANCE SUMMARY
    # ==========================================

    elements.append(
        Paragraph("2. Performance Summary", styles["Heading2"])
    )

    highest = dashboard_data["highest_student"]
    lowest = dashboard_data["lowest_student"]

    summary_data = [
        ["Metric", "Value"],
        [
            "Highest Average Marks",
            f'{highest["average_marks"]} - {highest["name"]}'
            if highest else "N/A"
        ],
        [
            "Lowest Average Marks",
            f'{lowest["average_marks"]} - {lowest["name"]}'
            if lowest else "N/A"
        ],
        ["Students On Track", str(dashboard_data["on_track_count"])],
        ["Students At Risk", str(dashboard_data["at_risk_count"])]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[85 * mm, 75 * mm]
    )

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(summary_table)

    elements.append(Spacer(1, 20))

    # ==========================================
    # 3. DEPARTMENT-WISE PERFORMANCE
    # ==========================================

    elements.append(
        Paragraph(
            "3. Department-wise Performance",
            styles["Heading2"]
        )
    )

    department_data = [["Department", "Average Marks"]]

    for department, average in dashboard_data[
        "department_performance"
    ].items():

        department_data.append([
            department,
            str(average)
        ])

    department_table = Table(
        department_data,
        colWidths=[85 * mm, 75 * mm],
        repeatRows=1
    )

    department_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(department_table)

    elements.append(Spacer(1, 20))

    # ==========================================
    # 4. SUBJECT-WISE PERFORMANCE
    # ==========================================

    elements.append(
        Paragraph(
            "4. Subject-wise Performance",
            styles["Heading2"]
        )
    )

    subject_data = [["Subject", "Average Marks"]]

    for subject, average in dashboard_data[
        "subject_performance"
    ].items():

        subject_data.append([
            subject,
            str(average)
        ])

    subject_table = Table(
        subject_data,
        colWidths=[85 * mm, 75 * mm],
        repeatRows=1
    )

    subject_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(subject_table)

    elements.append(Spacer(1, 20))

    # ==========================================
    # 5. SEMESTER-WISE PERFORMANCE
    # ==========================================

    elements.append(
        Paragraph(
            "5. Semester-wise Performance",
            styles["Heading2"]
        )
    )

    semester_data = [["Semester", "Average Marks"]]

    semester_performance = dashboard_data[
        "semester_performance"
    ]

    for semester in sorted(
        semester_performance,
        key=lambda value: int(value)
    ):

        semester_data.append([
            "Semester " + semester,
            str(semester_performance[semester])
        ])

    semester_table = Table(
        semester_data,
        colWidths=[85 * mm, 75 * mm],
        repeatRows=1
    )

    semester_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(semester_table)

    elements.append(Spacer(1, 20))

    # ==========================================
    # 6. GRADE DISTRIBUTION
    # ==========================================

    elements.append(
        Paragraph(
            "6. Grade Distribution",
            styles["Heading2"]
        )
    )

    grade_counts = Counter(
        student["overall_grade"]
        for student in dashboard_data["student_table"]
    )

    grade_data = [["Grade", "Number of Students"]]

    for grade in ["A", "B", "C", "D", "F"]:

        grade_data.append([
            grade,
            str(grade_counts.get(grade, 0))
        ])

    grade_table = Table(
        grade_data,
        colWidths=[85 * mm, 75 * mm],
        repeatRows=1
    )

    grade_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8)
    ]))

    elements.append(grade_table)

    elements.append(Spacer(1, 20))

    # ==========================================
    # 7. TOP PERFORMING STUDENTS
    # ==========================================

    elements.append(
        Paragraph(
            "7. Top Performing Students",
            styles["Heading2"]
        )
    )

    top_students_data = [
        ["Student ID", "Name", "Department", "Average Marks"]
    ]

    for student in dashboard_data["top_students"]:

        top_students_data.append([
            student["student_id"],
            student["name"],
            student["department"],
            str(student["average_marks"])
        ])

    top_students_table = Table(
        top_students_data,
        colWidths=[32 * mm, 45 * mm, 48 * mm, 35 * mm],
        repeatRows=1
    )

    top_students_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightblue),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("PADDING", (0, 0), (-1, -1), 6)
    ]))

    elements.append(top_students_table)

    elements.append(Spacer(1, 25))

    elements.append(
        Paragraph(
            "Generated by EduMetrics Student Performance Analysis System",
            styles["Italic"]
        )
    )

    # GENERATE PDF
    document.build(elements)

    pdf_buffer.seek(0)

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="EduMetrics_Dashboard_Report.pdf"
    )

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
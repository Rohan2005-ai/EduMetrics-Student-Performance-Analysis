// ==========================================
// STUDENT PERFORMANCE ANALYSIS DASHBOARD
// DYNAMIC MONGODB INTEGRATION
// ==========================================


// Store chart instances
let departmentChart;
let gradeChart;
let subjectChart;
let semesterPerformanceChart;

// ==========================================
// 1. FETCH DATA FROM FLASK API
// ==========================================

async function loadDashboard() {

    try {

        const response = await fetch("/api/dashboard");

        if (!response.ok) {
            throw new Error("Failed to fetch dashboard data");
        }

        const data = await response.json();

        console.log("MongoDB Data Retrieved Successfully!", data);


        // ==========================================
        // 2. DEPARTMENT-WISE PERFORMANCE CHART
        // ==========================================

        const departmentLabels =
            Object.keys(data.department_performance);

        const departmentValues =
            Object.values(data.department_performance);

        const departmentCtx =
            document.getElementById("departmentChart");

        if (departmentCtx) {

            if (departmentChart) {
                departmentChart.destroy();
            }

            departmentChart = new Chart(departmentCtx, {

                type: "bar",

                data: {

                    labels: departmentLabels,

                    datasets: [{

                        label: "Average Marks",

                        data: departmentValues,

                        backgroundColor: [
                            "#2563eb",
                            "#60a5fa",
                            "#10b981",
                            "#f59e0b",
                            "#8b5cf6"
                        ],

                        borderRadius: 6

                    }]

                },

                options: {

                    responsive: true,

                    maintainAspectRatio: true,

                    scales: {

                        y: {
                            beginAtZero: true,
                            max: 100
                        }

                    }

                }

            });

        }


        // ==========================================
        // 3. GRADE DISTRIBUTION CHART
        // ==========================================

        const gradeLabels = ["A", "B", "C", "D", "F"];

        const gradeValues = gradeLabels.map(
            grade => data.grade_distribution[grade] || 0
        );

        const gradeCtx =
            document.getElementById("gradeChart");

        if (gradeCtx) {

            if (gradeChart) {
                gradeChart.destroy();
            }

            gradeChart = new Chart(gradeCtx, {

                type: "doughnut",

                data: {

                    labels: gradeLabels,

                    datasets: [{

                        data: gradeValues,

                        backgroundColor: [
                            "#10b981",
                            "#2563eb",
                            "#f59e0b",
                            "#f97316",
                            "#ef4444"
                        ],

                        borderWidth: 2

                    }]

                },

                options: {

                    responsive: true,

                    plugins: {

                        legend: {
                            position: "bottom"
                        }

                    }

                }

            });

        }


        // ==========================================
        // 4. SUBJECT-WISE PERFORMANCE CHART
        // ==========================================

        const subjectLabels =
            Object.keys(data.subject_performance);

        const subjectValues =
            Object.values(data.subject_performance);

        const subjectCtx =
            document.getElementById("subjectChart");

        if (subjectCtx) {

            if (subjectChart) {
                subjectChart.destroy();
            }

            subjectChart = new Chart(subjectCtx, {

                type: "line",

                data: {

                    labels: subjectLabels,

                    datasets: [{

                        label: "Average Marks",

                        data: subjectValues,

                        borderColor: "#2563eb",

                        backgroundColor:
                            "rgba(37, 99, 235, 0.15)",

                        fill: true,

                        tension: 0.4,

                        pointRadius: 5

                    }]

                },

                options: {

                    responsive: true,

                    scales: {

                        y: {
                            beginAtZero: true,
                            max: 100
                        }

                    }

                }

            });

        }

// ==========================================
// SEMESTER-WISE PERFORMANCE TREND CHART
// ==========================================

const semesterLabels = Object.keys(
    data.semester_performance
).sort((a, b) => Number(a) - Number(b));

const semesterValues = semesterLabels.map(
    semester => data.semester_performance[semester]
);

const semesterCtx = document.getElementById(
    "semesterPerformanceChart"
);

if (semesterCtx) {

    if (semesterPerformanceChart) {
        semesterPerformanceChart.destroy();
    }

    semesterPerformanceChart = new Chart(semesterCtx, {

        type: "line",

        data: {

            labels: semesterLabels.map(
                semester => "Semester " + semester
            ),

            datasets: [{

                label: "Average Marks",

                data: semesterValues,

                borderColor: "#10b981",

                backgroundColor: "rgba(16, 185, 129, 0.15)",

                fill: true,

                tension: 0.4,

                pointRadius: 5

            }]

        },

        options: {

            responsive: true,

            scales: {

                y: {
                    beginAtZero: true,
                    max: 100,
                    title: {
                        display: true,
                        text: "Average Marks"
                    }
                }

            },

            plugins: {

                legend: {
                    position: "top"
                },

                title: {
                    display: true,
                    text: "Semester-wise Academic Performance"
                }

            }

        }

    });

}
        // ==========================================
        // 5. TOP PERFORMING STUDENTS TABLE
        // ==========================================

        const studentTable =
            document.getElementById("studentTable");

        if (studentTable) {

            studentTable.innerHTML = "";

           data.student_table.forEach(student => {

    const row = document.createElement("tr");

    row.dataset.semester = String(student.semester ?? "");
    row.dataset.grade = student.overall_grade ?? "";
    row.dataset.status = student.performance_status ?? "";

    [
        student.student_id,
        student.name,
        student.department,
        student.average_marks,
        student.performance_status
    ].forEach((value, index) => {

        const cell = document.createElement("td");

        if (index === 4) {

            const badge = document.createElement("span");

            badge.textContent = value ?? "N/A";

            badge.className =
                "status-badge " +
                (value === "At Risk" ? "at-risk" : "on-track");

            cell.appendChild(badge);

        } else {

            cell.textContent = value ?? "-";

        }

        row.appendChild(cell);

    });

    studentTable.appendChild(row);

});

 

// ==========================================
// STUDENT SEARCH, ADVANCED FILTERS,
// SORTING & PAGINATION
// ==========================================

const studentSearch = document.getElementById("studentSearch");
const departmentFilter = document.getElementById("departmentFilter");
const marksSort = document.getElementById("marksSort");

const semesterFilter = document.getElementById("semesterFilter");
const gradeFilter = document.getElementById("gradeFilter");
const statusFilter = document.getElementById("statusFilter");

const resetFiltersBtn = document.getElementById("resetFiltersBtn");

// PAGINATION ELEMENTS
const paginationInfo = document.getElementById("paginationInfo");
const paginationButtons = document.getElementById("paginationButtons");

// PAGINATION SETTINGS
const rowsPerPage = 10;
let currentPage = 1;

// Store original student order
const originalStudentRows = Array.from(
    studentTable.querySelectorAll("tr")
);

if (
    studentSearch &&
    departmentFilter &&
    marksSort &&
    semesterFilter &&
    gradeFilter &&
    statusFilter &&
    resetFiltersBtn &&
    paginationInfo &&
    paginationButtons
) {

    function filterAndSortStudents() {

        const searchValue =
            studentSearch.value.toLowerCase().trim();

        const selectedDepartment =
            departmentFilter.value.toLowerCase();

        const sortValue = marksSort.value;

        const selectedSemester = semesterFilter.value;
        const selectedGrade = gradeFilter.value;
        const selectedStatus = statusFilter.value;

        let rows = [...originalStudentRows];

        // SORT STUDENTS BY MARKS

        if (sortValue === "high") {

            rows.sort((a, b) => {
                return Number(b.cells[3].textContent) -
                       Number(a.cells[3].textContent);
            });

        } else if (sortValue === "low") {

            rows.sort((a, b) => {
                return Number(a.cells[3].textContent) -
                       Number(b.cells[3].textContent);
            });

        }

        // APPLY ALL FILTERS

        const filteredRows = rows.filter(row => {

            const studentId =
                row.cells[0].textContent.toLowerCase();

            const studentName =
                row.cells[1].textContent.toLowerCase();

            const department =
                row.cells[2].textContent.toLowerCase();

            const matchesSearch =
                studentId.includes(searchValue) ||
                studentName.includes(searchValue);

            const matchesDepartment =
                selectedDepartment === "" ||
                department === selectedDepartment;

            const matchesSemester =
                selectedSemester === "" ||
                row.dataset.semester === selectedSemester;

            const matchesGrade =
                selectedGrade === "" ||
                row.dataset.grade === selectedGrade;

            const matchesStatus =
                selectedStatus === "" ||
                row.dataset.status === selectedStatus;

            return (
                matchesSearch &&
                matchesDepartment &&
                matchesSemester &&
                matchesGrade &&
                matchesStatus
            );

        });

        // RESET TO FIRST PAGE AFTER FILTERING
        currentPage = 1;

        displayStudentPage(filteredRows);

    }


    // DISPLAY STUDENTS FOR CURRENT PAGE

    function displayStudentPage(filteredRows) {

        const totalStudents = filteredRows.length;

        const totalPages = Math.ceil(
            totalStudents / rowsPerPage
        );

        if (currentPage > totalPages) {
            currentPage = Math.max(1, totalPages);
        }

        const startIndex = (currentPage - 1) * rowsPerPage;

        const endIndex = startIndex + rowsPerPage;

        const visibleRows = filteredRows.slice(
            startIndex,
            endIndex
        );

        // CLEAR AND DISPLAY CURRENT PAGE

        studentTable.innerHTML = "";

        visibleRows.forEach(row => {
            studentTable.appendChild(row);
        });

        // UPDATE PAGINATION INFORMATION

        if (totalStudents === 0) {

            paginationInfo.textContent = "No students found";

        } else {

            paginationInfo.textContent =
                `Showing ${startIndex + 1}–${Math.min(endIndex, totalStudents)} of ${totalStudents} students`;

        }

        // GENERATE PAGINATION BUTTONS

        paginationButtons.innerHTML = "";

        // PREVIOUS BUTTON

        const previousButton = document.createElement("button");

        previousButton.textContent = "Previous";
        previousButton.disabled = currentPage === 1;

        previousButton.addEventListener("click", function () {

            if (currentPage > 1) {

                currentPage--;

                displayStudentPage(filteredRows);

            }

        });

        paginationButtons.appendChild(previousButton);

        // PAGE NUMBER BUTTONS

        for (let page = 1; page <= totalPages; page++) {

            const pageButton = document.createElement("button");

            pageButton.textContent = page;

            if (page === currentPage) {
                pageButton.classList.add("active");
            }

            pageButton.addEventListener("click", function () {

                currentPage = page;

                displayStudentPage(filteredRows);

            });

            paginationButtons.appendChild(pageButton);

        }

        // NEXT BUTTON

        const nextButton = document.createElement("button");

        nextButton.textContent = "Next";

        nextButton.disabled =
            currentPage === totalPages || totalPages === 0;

        nextButton.addEventListener("click", function () {

            if (currentPage < totalPages) {

                currentPage++;

                displayStudentPage(filteredRows);

            }

        });

        paginationButtons.appendChild(nextButton);

    }


    // FILTER EVENT LISTENERS

    studentSearch.addEventListener(
        "input",
        filterAndSortStudents
    );

    departmentFilter.addEventListener(
        "change",
        filterAndSortStudents
    );

    marksSort.addEventListener(
        "change",
        filterAndSortStudents
    );

    semesterFilter.addEventListener(
        "change",
        filterAndSortStudents
    );

    gradeFilter.addEventListener(
        "change",
        filterAndSortStudents
    );

    statusFilter.addEventListener(
        "change",
        filterAndSortStudents
    );


    // RESET ALL FILTERS

    resetFiltersBtn.addEventListener("click", function () {

        studentSearch.value = "";
        departmentFilter.value = "";
        marksSort.value = "";

        semesterFilter.value = "";
        gradeFilter.value = "";
        statusFilter.value = "";

        filterAndSortStudents();

    });


    // INITIALIZE PAGINATION

    filterAndSortStudents();

}
        }

        // ==========================================
        // 6. AT-RISK STUDENTS TABLE
        // ==========================================

        const riskTable =
            document.querySelector("#risk tbody");

        if (riskTable) {

            riskTable.innerHTML = "";

            data.at_risk_students.forEach(student => {

                const row = document.createElement("tr");

                [
                    student.student_id,
                    student.name,
                    student.average_marks,
                    student.attendance_percentage + "%"
                ].forEach(value => {

                    const cell = document.createElement("td");

                    cell.textContent = value;

                    row.appendChild(cell);

                });

                riskTable.appendChild(row);

            });

        }


        // ==========================================
        // 7. DASHBOARD STATISTICS
        // ==========================================

        const statistics = {

            totalStudents: data.total_students,

            overallAverage: data.overall_average,

            passPercentage: data.pass_percentage,

            averageAttendance: data.average_attendance

        };

        console.log("Dashboard Statistics:", statistics);

// ==========================================
// ADDITIONAL PERFORMANCE SUMMARY STATISTICS
// ==========================================

// HIGHEST PERFORMING STUDENT

const highestStudent = data.highest_student;

const highestMarksElement =
    document.getElementById("highestAverageMarks");

const highestNameElement =
    document.getElementById("highestStudentName");

if (highestStudent) {

    highestMarksElement.textContent =
        Number(highestStudent.average_marks).toFixed(2);

    highestNameElement.textContent =
        highestStudent.name;

} else {

    highestMarksElement.textContent = "N/A";

    highestNameElement.textContent = "No student data";

}


// LOWEST PERFORMING STUDENT

const lowestStudent = data.lowest_student;

const lowestMarksElement =
    document.getElementById("lowestAverageMarks");

const lowestNameElement =
    document.getElementById("lowestStudentName");

if (lowestStudent) {

    lowestMarksElement.textContent =
        Number(lowestStudent.average_marks).toFixed(2);

    lowestNameElement.textContent =
        lowestStudent.name;

} else {

    lowestMarksElement.textContent = "N/A";

    lowestNameElement.textContent = "No student data";

}


// STUDENTS ON TRACK

document.getElementById("onTrackStudents").textContent =
    data.on_track_count ?? 0;


// STUDENTS AT RISK

document.getElementById("atRiskStudentsCount").textContent =
    data.at_risk_count ?? 0;
        // ==========================================
        // 8. DASHBOARD INITIALIZATION
        // ==========================================

        console.log(
            "Student Performance Dashboard Loaded Successfully!"
        );

    }

    catch (error) {

        console.error(
            "Dashboard Loading Error:",
            error
        );

    }

}


// ==========================================
// 9. INITIALIZE DASHBOARD
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    loadDashboard();

});

// ==========================================
// 10. ATTENDANCE DATA INTEGRATION
// ==========================================

async function loadAttendance() {

    try {

        const response = await fetch("/api/attendance");

        const result = await response.json();

        const attendanceTable = document.getElementById("attendanceTable");

        attendanceTable.innerHTML = "";

        result.attendance.forEach(record => {

            const row = document.createElement("tr");

            row.innerHTML = `
                <td>${record.student_id}</td>
                <td>${record.subject}</td>
                <td>${record.total_classes}</td>
                <td>${record.classes_attended}</td>
                <td>${record.attendance_percentage}%</td>
                <td>${record.status}</td>
            `;

            attendanceTable.appendChild(row);

        });

    } catch (error) {

        console.error("Attendance Loading Error:", error);

    }

}


// Load attendance records

document.addEventListener("DOMContentLoaded", function () {

    loadAttendance();

});

// INDIVIDUAL STUDENT PERFORMANCE

document.addEventListener("DOMContentLoaded", function () {

    let individualSubjectChart = null;
    let individualMarksComparisonChart = null;
    const searchInput = document.getElementById("individualStudentSearch");
    const searchButton = document.getElementById("searchStudentBtn");
    const message = document.getElementById("studentSearchMessage");
    const details = document.getElementById("individualStudentDetails");

    async function searchStudent() {

        const studentId = searchInput.value.trim().toUpperCase();

        if (!studentId) {
            message.textContent = "Please enter a Student ID.";
            details.style.display = "none";
            return;
        }

        message.textContent = "Searching student...";
        details.style.display = "none";

        try {

            const response = await fetch(
                `/api/student/${encodeURIComponent(studentId)}`
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || "Student not found.");
            }

            // STUDENT INFORMATION
            document.getElementById("individualStudentId").textContent =
                data.student.student_id;

            document.getElementById("individualStudentName").textContent =
                data.student.name;

            document.getElementById("individualStudentDepartment").textContent =
                data.student.department;

            document.getElementById("individualStudentSemester").textContent =
                data.student.semester;

            // ACADEMIC OVERVIEW
            document.getElementById("individualAverageMarks").textContent =
                Number(data.average_marks).toFixed(2);

            document.getElementById("individualAverageAttendance").textContent =
                Number(data.average_attendance).toFixed(2) + "%";

            document.getElementById("individualOverallGrade").textContent =
                data.overall_grade;

            document.getElementById("individualPerformanceStatus").textContent =
                data.performance_status;

            // SUBJECT-WISE MARKS
            const marksTable = document.getElementById("individualMarksTable");
            marksTable.innerHTML = "";

            data.marks.forEach(mark => {

                const row = document.createElement("tr");

                [
                    mark.subject,
                    mark.internal_marks,
                    mark.external_marks,
                    mark.total_marks,
                    mark.grade,
                    mark.result
                ].forEach(value => {
                    const cell = document.createElement("td");
                    cell.textContent = value ?? "-";
                    row.appendChild(cell);
                });

                marksTable.appendChild(row);
            });

// INDIVIDUAL STUDENT SUBJECT PERFORMANCE CHART

const chartCanvas = document.getElementById("individualSubjectChart");

if (individualSubjectChart) {
    individualSubjectChart.destroy();
}

individualSubjectChart = new Chart(chartCanvas, {
    type: "bar",

    data: {
        labels: data.marks.map(mark => mark.subject),

        datasets: [{
            label: "Total Marks",
            data: data.marks.map(mark => mark.total_marks),
            borderWidth: 1
        }]
    },

    options: {
        responsive: true,
        maintainAspectRatio: false,

        scales: {
            y: {
                beginAtZero: true,
                max: 100,
                title: {
                    display: true,
                    text: "Marks"
                }
            },

            x: {
                title: {
                    display: true,
                    text: "Subjects"
                }
            }
        },

        plugins: {
            legend: {
                display: true
            },

            title: {
                display: true,
                text: "Individual Student Subject-wise Marks"
            }
        }
    }
});
// ==========================================
// INTERNAL VS EXTERNAL MARKS COMPARISON
// ==========================================

const comparisonCanvas = document.getElementById(
    "individualMarksComparisonChart"
);

if (comparisonCanvas) {

    if (individualMarksComparisonChart) {
        individualMarksComparisonChart.destroy();
    }

    individualMarksComparisonChart = new Chart(comparisonCanvas, {

        type: "bar",

        data: {
            labels: data.marks.map(mark => mark.subject),

            datasets: [
                {
                    label: "Internal Marks",
                    data: data.marks.map(mark => mark.internal_marks),
                    borderWidth: 1
                },
                {
                    label: "External Marks",
                    data: data.marks.map(mark => mark.external_marks),
                    borderWidth: 1
                }
            ]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            scales: {
                y: {
                    beginAtZero: true,
                    title: {
                        display: true,
                        text: "Marks"
                    }
                },

                x: {
                    title: {
                        display: true,
                        text: "Subjects"
                    }
                }
            },

            plugins: {
                legend: {
                    display: true,
                    position: "top"
                },

                title: {
                    display: true,
                    text: "Internal vs External Marks"
                }
            }
        }
    });
}
            // SUBJECT-WISE ATTENDANCE
            const attendanceTable =
                document.getElementById("individualAttendanceTable");

            attendanceTable.innerHTML = "";

            data.attendance.forEach(record => {

                const row = document.createElement("tr");

                [
                    record.subject,
                    record.total_classes,
                    record.classes_attended,
                    Number(record.attendance_percentage).toFixed(2) + "%",
                    record.status
                ].forEach(value => {
                    const cell = document.createElement("td");
                    cell.textContent = value ?? "-";
                    row.appendChild(cell);
                });

                attendanceTable.appendChild(row);
            });

            // ACADEMIC RISK ANALYSIS
            document.getElementById("individualFailedSubjects").textContent =
                data.failed_subjects;

            details.style.display = "block";
            message.textContent = "Student details loaded successfully.";

        } catch (error) {

            message.textContent = error.message;
            details.style.display = "none";

            console.error("Student search error:", error);
        }
    }

    searchButton.addEventListener("click", searchStudent);

    searchInput.addEventListener("keydown", function (event) {
        if (event.key === "Enter") {
            searchStudent();
        }
    });
    // DOWNLOAD INDIVIDUAL STUDENT PDF REPORT

    const downloadReportButton = document.getElementById(
        "downloadStudentReportBtn"
    );

    if (downloadReportButton) {

        downloadReportButton.addEventListener("click", async function () {

            const studentId = searchInput.value.trim().toUpperCase();

            if (!studentId) {
                message.textContent = "Please enter a Student ID first.";
                return;
            }

            try {

                message.textContent = "Generating PDF report...";

                const response = await fetch(
                    `/api/student/${encodeURIComponent(studentId)}/report`
                );

                if (!response.ok) {
                    const errorData = await response.json();
                    throw new Error(
                        errorData.error || "Unable to generate PDF report."
                    );
                }

                const blob = await response.blob();

                const downloadUrl = URL.createObjectURL(blob);

                const link = document.createElement("a");

                link.href = downloadUrl;
                link.download = `${studentId}_Performance_Report.pdf`;

                document.body.appendChild(link);
                link.click();
                link.remove();

                setTimeout(() => {
                    URL.revokeObjectURL(downloadUrl);
                }, 1000);

                message.textContent = "PDF report downloaded successfully.";

            } catch (error) {

                message.textContent = error.message;

                console.error("PDF Generation Error:", error);

            }

        });

    }
});
// ==========================================
// STUDENT PERFORMANCE COMPARISON
// ==========================================

document.addEventListener("DOMContentLoaded", function () {

    const student1Input = document.getElementById("compareStudent1");
    const student2Input = document.getElementById("compareStudent2");

    const compareButton = document.getElementById("compareStudentsBtn");

    const comparisonMessage = document.getElementById("comparisonMessage");

    const comparisonResults = document.getElementById("comparisonResults");

    let studentComparisonChart = null;


    // COMPARE TWO STUDENTS

    async function compareStudents() {

        const student1 = student1Input.value.trim().toUpperCase();
        const student2 = student2Input.value.trim().toUpperCase();

        // VALIDATION

        if (!student1 || !student2) {

            comparisonMessage.textContent =
                "Please enter both Student IDs.";

            comparisonResults.style.display = "none";

            return;
        }

        if (student1 === student2) {

            comparisonMessage.textContent =
                "Please enter two different Student IDs.";

            comparisonResults.style.display = "none";

            return;
        }

        comparisonMessage.textContent =
            "Comparing student performance...";

        comparisonResults.style.display = "none";

        compareButton.disabled = true;


        try {

            // FETCH COMPARISON DATA FROM FLASK

            const response = await fetch(
                `/api/compare-students?student1=${encodeURIComponent(student1)}&student2=${encodeURIComponent(student2)}`
            );

            const data = await response.json();

            if (!response.ok) {

                throw new Error(
                    data.error || "Unable to compare students."
                );

            }

            const s1 = data.student1;
            const s2 = data.student2;


            // UPDATE STUDENT NAMES

            document.getElementById("comparisonName1").textContent =
                s1.student.name;

            document.getElementById("comparisonName2").textContent =
                s2.student.name;

            document.getElementById("comparisonMarksName1").textContent =
                s1.student.name;

            document.getElementById("comparisonMarksName2").textContent =
                s2.student.name;


            // ==========================================
            // ACADEMIC OVERVIEW COMPARISON TABLE
            // ==========================================

            const overviewTable =
                document.getElementById("comparisonOverviewTable");

            overviewTable.innerHTML = "";

            const overviewData = [

                [
                    "Student ID",
                    s1.student.student_id,
                    s2.student.student_id
                ],

                [
                    "Department",
                    s1.student.department,
                    s2.student.department
                ],

                [
                    "Semester",
                    s1.student.semester,
                    s2.student.semester
                ],

                [
                    "Average Marks",
                    s1.average_marks,
                    s2.average_marks
                ],

                [
                    "Average Attendance",
                    s1.average_attendance + "%",
                    s2.average_attendance + "%"
                ],

                [
                    "Overall Grade",
                    s1.overall_grade,
                    s2.overall_grade
                ],

                [
                    "Performance Status",
                    s1.performance_status,
                    s2.performance_status
                ],

                [
                    "Failed Subjects",
                    s1.failed_subjects,
                    s2.failed_subjects
                ]

            ];


            overviewData.forEach(record => {

                const row = document.createElement("tr");

                record.forEach(value => {

                    const cell = document.createElement("td");

                    cell.textContent = value ?? "-";

                    row.appendChild(cell);

                });

                overviewTable.appendChild(row);

            });


            // ==========================================
            // SUBJECT-WISE MARKS COMPARISON TABLE
            // ==========================================

            const marksTable =
                document.getElementById("comparisonMarksTable");

            marksTable.innerHTML = "";

            const student1Marks = new Map(
                s1.marks.map(mark => [
                    mark.subject,
                    mark.total_marks
                ])
            );

            const student2Marks = new Map(
                s2.marks.map(mark => [
                    mark.subject,
                    mark.total_marks
                ])
            );

            const allSubjects = [
                ...new Set([
                    ...student1Marks.keys(),
                    ...student2Marks.keys()
                ])
            ].sort();

            allSubjects.forEach(subject => {

                const row = document.createElement("tr");

                const values = [

                    subject,

                    student1Marks.has(subject)
                        ? student1Marks.get(subject)
                        : "-",

                    student2Marks.has(subject)
                        ? student2Marks.get(subject)
                        : "-"

                ];

                values.forEach(value => {

                    const cell = document.createElement("td");

                    cell.textContent = value;

                    row.appendChild(cell);

                });

                marksTable.appendChild(row);

            });


            // ==========================================
            // STUDENT PERFORMANCE COMPARISON CHART
            // ==========================================

            const chartCanvas = document.getElementById(
                "studentComparisonChart"
            );

            if (chartCanvas) {

                if (studentComparisonChart) {
                    studentComparisonChart.destroy();
                }

                studentComparisonChart = new Chart(chartCanvas, {

                    type: "bar",

                    data: {

                        labels: allSubjects,

                        datasets: [

                            {
                                label: s1.student.name,

                                data: allSubjects.map(subject =>
                                    student1Marks.has(subject)
                                        ? student1Marks.get(subject)
                                        : null
                                ),

                                backgroundColor: "#2563eb",

                                borderRadius: 5
                            },

                            {
                                label: s2.student.name,

                                data: allSubjects.map(subject =>
                                    student2Marks.has(subject)
                                        ? student2Marks.get(subject)
                                        : null
                                ),

                                backgroundColor: "#10b981",

                                borderRadius: 5
                            }

                        ]

                    },

                    options: {

                        responsive: true,

                        maintainAspectRatio: false,

                        scales: {

                            y: {

                                beginAtZero: true,

                                max: 100,

                                title: {

                                    display: true,

                                    text: "Total Marks"

                                }

                            },

                            x: {

                                title: {

                                    display: true,

                                    text: "Subjects"

                                }

                            }

                        },

                        plugins: {

                            legend: {

                                position: "top"

                            },

                            title: {

                                display: true,

                                text: "Subject-wise Student Performance Comparison"

                            }

                        }

                    }

                });

            }


            // DISPLAY RESULTS

            comparisonResults.style.display = "block";

            comparisonMessage.textContent =
                "Student performance comparison completed successfully.";

        }

        catch (error) {

            comparisonMessage.textContent = error.message;

            comparisonResults.style.display = "none";

            console.error("Student Comparison Error:", error);

        }

        finally {

            compareButton.disabled = false;

        }

    }


    // BUTTON CLICK EVENT

    if (compareButton) {

        compareButton.addEventListener(
            "click",
            compareStudents
        );

    }

});
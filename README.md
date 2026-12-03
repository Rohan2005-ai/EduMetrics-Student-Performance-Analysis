# EduMetrics – Student Performance Analysis System

## 1. Project Overview

EduMetrics is a web-based Student Performance Analysis System developed to analyze students' academic performance and attendance records. It provides an interactive dashboard that helps users understand student performance through statistical summaries, charts, tables, and individual student reports.

The system uses Python Flask for backend development, MongoDB for data storage, and HTML, CSS, JavaScript, and Chart.js for the frontend.

## 2. Project Objectives

- Analyze students' academic performance.
- Monitor student attendance records.
- Identify top-performing and at-risk students.
- Analyze department-wise and subject-wise performance.
- Compare the academic performance of two students.
- Generate downloadable student and dashboard reports.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| MongoDB | Database management |
| PyMongo | Python-MongoDB connectivity |
| HTML | Webpage structure |
| CSS | Styling and responsive design |
| JavaScript | Frontend functionality |
| Chart.js | Data visualization |
| VS Code | Development environment |

## 4. Key Features

- Interactive student performance dashboard.
- Overall academic performance statistics.
- Department-wise performance analysis.
- Subject-wise performance analysis.
- Grade distribution visualization.
- Top-performing student identification.
- At-risk student identification.
- Student search and advanced filtering.
- Individual student performance analysis.
- Student performance comparison.
- Attendance analysis.
- CSV export of student records.
- Individual student PDF reports.
- Downloadable dashboard summary report.
- Responsive user interface.

## 5. Project Folder Structure

```text
Student_Performance_Analysis/
│
├── analysis/
│   ├── advanced_analysis.py
│   └── mongodb_aggregation.py
│
├── database/
│   ├── analytics.py
│   ├── attendance_data.py
│   ├── db_connection.py
│   ├── marks_data.py
│   └── sample_data.py
│
├── static/
│   ├── css/
│   │   └── style.css
│   │
│   └── js/
│       └── script.js
│
├── templates/
│   └── index.html
│
├── venv/
│
├── app.py
├── requirements.txt
└── README.md
```

## 6. Database Configuration

The project uses MongoDB as its database.

**Database Name:** StudentPerformanceDB

**Collections:**
- Students
- Marks
- Attendance

MongoDB connection:

```python
mongodb://localhost:27017/
```

Make sure MongoDB is installed and running before starting the application.

## 7. Installation and Setup

### Step 1: Clone or Download the Project

Download the project and open its main folder in Visual Studio Code.

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\activate
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5: Start MongoDB

Ensure that the MongoDB server is running locally.

## 8. Running the Application

Run the following command in the VS Code terminal:

```bash
python app.py
```

After starting the Flask application, open the following address in your browser:

```text
http://127.0.0.1:5000/
```

## 9. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Loads the dashboard |
| GET | `/api/dashboard` | Retrieves dashboard analytics |
| GET | `/api/attendance` | Retrieves attendance records |
| GET | `/api/student/<student_id>` | Retrieves individual student performance |

## 10. Expected Outcome

EduMetrics provides an interactive platform for analyzing student academic performance and attendance. It helps identify students who require academic attention, compare performance across departments and subjects, and generate reports for further analysis.

## 11. Conclusion

The Student Performance Analysis System demonstrates how web technologies, database management, and data visualization can be integrated to analyze academic information effectively. The application provides meaningful insights through interactive visualizations and downloadable reports.
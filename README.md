# Student Performance Analysis System - Web Interface

A professional web-based student performance management system built with Flask, MySQL, and Chart.js with advanced analytics and reporting.

## ✨ Features

### Core Features
- **🔐 Authentication** - Secure login system with role-based access (Admin/Teacher)
- **📊 Dashboard** - Real-time overview with statistics, charts, and performance metrics
- **👥 Student Management** - Complete CRUD operations for student records
- **📈 Advanced Analytics** - Multiple chart types and performance visualizations
- **🔍 Search & Filter** - Quick search and filtering capabilities

### New Advanced Features
- **✏️ Edit Student Records** - Update student information and marks
- **📤 Bulk Upload** - Import multiple students from CSV/Excel files
- **📊 Grade Assignment** - Automatic letter grade calculation (A+, A, B, C, D, F)
- **✅ Pass/Fail Status** - Automatic status based on passing criteria
- **📝 Comments & Notes** - Add teacher remarks for each student
- **📥 Data Export** - Download reports as PDF or CSV
- **🎯 Performance Rankings** - Top 5 and Bottom 5 performers
- **📋 Class Statistics** - Subject-wise class performance analysis
- **🏆 Grade Distribution** - Visual representation of grade distribution
- **👥 Attendance Tracking** - Monitor and analyze attendance patterns

### Analytics & Reporting
- Subject-wise performance analysis
- Pass percentage and failure tracking
- Grade distribution charts
- Performance trend visualization
- Comparative student analysis
- Downloadable PDF reports with formatted tables
- CSV export for further analysis

## Prerequisites

- Python 3.8+
- MySQL Server running locally (or remote)
- pip (Python package manager)

## Installation

### 1. Create a MySQL Database

Open your MySQL command line and run:

```sql
CREATE DATABASE student;
USE student;
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Update Database Credentials (if needed)

Edit `app.py` and update the MySQL connection details (around line 32-37):

```python
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",           # Change to your MySQL username
        password="",           # Change to your MySQL password
        database="student"
    )
```

## Running the Application

```bash
python app.py
```

The application will start at `http://localhost:5000`

### Default Credentials
- **Username:** admin
- **Password:** admin123

## File Structure

```
vt project/
├── app.py                    # Main Flask application
├── requirements.txt          # Project dependencies
├── README.md                 # This file
├── static/
│   ├── css/
│   │   └── style.css         # Global styling
│   └── js/
│       └── script.js         # Client-side JavaScript
├── templates/
│   ├── base.html             # Base template with navigation
│   ├── login.html            # Login page
│   ├── dashboard.html        # Dashboard with charts
│   ├── students.html         # Students list and management
│   ├── add_student.html      # Add new student form
│   ├── edit_student.html     # Edit student details
│   ├── analytics.html        # Advanced analytics page
│   ├── bulk_upload.html      # Bulk upload page
│   └── 404.html              # Error page
└── uploads/                  # Temporary CSV/Excel upload folder
```

## API Endpoints

### Authentication
- `GET/POST /login` - User login
- `GET /logout` - User logout

### Student Management
- `GET / ` - Dashboard with statistics
- `GET /students` - View all students
- `GET/POST /add-student` - Add new student
- `GET/POST /edit-student/<id>` - Edit student details
- `DELETE /delete-student/<id>` - Delete student
- `GET/POST /bulk-upload` - Bulk import students

### Analytics & Reports
- `GET /analytics` - Advanced analytics page
- `GET /export-pdf` - Download PDF report
- `GET /export-csv` - Download CSV export

### API Endpoints
- `GET /api/chart-data` - Chart data for visualizations
- `GET /api/class-performance` - Class-wide statistics
- `GET /api/grade-distribution` - Grade distribution data
- `GET /api/top-performers` - Top 5 students
- `GET /api/bottom-performers` - Bottom 5 students
- `GET /api/search-students` - Search students

## Bulk Upload Format

Your CSV or Excel file should contain these columns:

| name | roll_no | maths | science | english | attendence | comments |
|------|---------|-------|---------|---------|------------|----------|
| Aman | 1 | 85 | 90 | 88 | 95.5 | Good performance |
| Riya | 2 | 92 | 88 | 95 | 98.0 | Excellent |

**Note:** Comments field is optional

## Key Features Explained

### Grade System
- **A+** - 90% and above
- **A** - 80-89%
- **B** - 70-79%
- **C** - 60-69%
- **D** - 40-59%
- **F** - Below 40%

### Pass/Fail Criteria
- **Pass** - Average marks ≥ 40%
- **Fail** - Average marks < 40%

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'teacher') DEFAULT 'teacher',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

### Students Table
```sql
CREATE TABLE student (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    roll_no INT,
    maths INT,
    science INT,
    english INT,
    attendence FLOAT,
    comments TEXT,
    semester INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
)
```

## Technologies Used

- **Backend:** Flask (Python web framework)
- **Database:** MySQL
- **Frontend:** HTML5, CSS3, JavaScript
- **Charts:** Chart.js
- **PDF Generation:** ReportLab
- **Security:** Werkzeug (password hashing)
- **Data Processing:** Pandas, NumPy

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Troubleshooting

### MySQL Connection Error
- Ensure MySQL server is running
- Verify credentials in `app.py`
- Check database exists: `SHOW DATABASES;`

### Port Already in Use
Change the port in `app.py` from 5000 to another port:
```python
app.run(debug=True, port=5001)
```

### Dependencies Installation Issues
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Future Enhancements

- Email notifications for parents
- Student login portals
- Predictive analysis using ML
- Mobile app version
- Real-time notifications
- Parent-teacher communication
- Semester/annual reports
- Student progress tracking over time

## License

This project is open source and available for educational purposes.

## Support

For issues or questions, please check the source code or documentation.


### Start the Flask Server

```bash
python app.py
```

The application will start at: **http://localhost:5000**

## Usage

### Dashboard
- View total students, average marks, attendance, and top performer
- See quick charts and recent student data

### Students Page
- View all students in a detailed table
- Search students by name or roll number
- Delete students

### Analytics Page
- View comprehensive charts:
  - Average marks by subject (Doughnut chart)
  - Student performance distribution (Horizontal bar chart)
  - Attendance statistics (Radar chart)
  - Subject-wise performance (Line chart)

### Add Student
- Add new students to the database
- Form validates all inputs

## Project Structure

```
vt project/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── templates/            # HTML templates
│   ├── base.html         # Base template
│   ├── dashboard.html    # Dashboard page
│   ├── students.html     # Students list
│   ├── analytics.html    # Analytics page
│   └── add_student.html  # Add student form
└── static/              # Static files
    ├── css/
    │   └── style.css    # Styling
    └── js/
        └── script.js    # JavaScript functions
```

## Database Schema

### Student Table
```sql
CREATE TABLE IF NOT EXISTS student (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    roll_no INT,
    maths INT,
    science INT,
    english INT,
    attendence FLOAT
);
```

## Features Explained

### 1. **Automatic Data Initialization**
   - If the database is empty, random student data is automatically inserted

### 2. **Statistics Calculation**
   - Average marks calculated across three subjects
   - Automatic identification of top performer

### 3. **Interactive Charts**
   - Real-time data visualization using Chart.js
   - Multiple chart types: Bar, Line, Doughnut, Radar

### 4. **Responsive Design**
   - Works on desktop, tablet, and mobile devices
   - Beautiful gradient backgrounds and smooth animations

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| / | GET | Dashboard page |
| /students | GET | All students page |
| /analytics | GET | Analytics page |
| /add-student | GET/POST | Add new student |
| /delete-student/<id> | DELETE | Delete a student |
| /api/chart-data | GET | Get chart data (JSON) |

## Troubleshooting

### MySQL Connection Error
- Ensure MySQL server is running
- Check username and password in `app.py`
- Verify database "student" exists

### Port Already in Use
- Change the port in `app.py`:
  ```python
  app.run(debug=True, port=5001)  # Use different port
  ```

### Dependencies Installation Failed
- Use a virtual environment:
  ```bash
  python -m venv venv
  venv\Scripts\activate
  pip install -r requirements.txt
  ```

## Future Enhancements

- 📧 Email notifications for performance updates
- 🔐 User authentication and roles
- 📄 PDF report generation
- 📱 Mobile app version
- 🗓️ Class schedule management
- 💬 Parent-Teacher communication

## License

This project is open source and available under the MIT License.

## Author

Created with ❤️ for educational institutions

---

**Happy Learning!** 🎓

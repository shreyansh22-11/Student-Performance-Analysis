from flask import Flask, render_template, request, jsonify, redirect, session, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import mysql.connector
import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import random
import os
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from functools import wraps
import csv

app = Flask(__name__)
app.secret_key = 'your_secret_key_change_this'
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv', 'xlsx'}

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Database connection
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="student"
    )

# Initialize database with new schema
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50) UNIQUE NOT NULL,
        password VARCHAR(255) NOT NULL,
        role ENUM('admin', 'teacher') DEFAULT 'teacher',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Create student table with new fields
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student (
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
    """)
    
    # Add default admin user if not exists
    cursor.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
    if cursor.fetchone()[0] == 0:
        hashed_pass = generate_password_hash('admin123')
        cursor.execute(
            "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
            ('admin', hashed_pass, 'admin')
        )
        conn.commit()
    
    # Add sample students if empty
    cursor.execute("SELECT COUNT(*) FROM student")
    count = cursor.fetchone()[0]
    
    if count == 0:
        names = ["Aman", "Riya", "Karan", "Sneha", "Vikram", "Meena", 
                 "Rohit", "Priya", "Arjun", "Simran"]
        for i, name in enumerate(names, start=1):
            maths = random.randint(40, 100)
            science = random.randint(40, 100)
            english = random.randint(40, 100)
            attendence = round(random.uniform(70, 100), 2)
            cursor.execute("""
                INSERT INTO student (name, roll_no, maths, science, english, attendence, comments, semester) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (name, i, maths, science, english, attendence, "Good performance", 1))
        conn.commit()
    
    cursor.close()
    conn.close()

# Decorator for login required
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function

# Get all students
def get_all_students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, roll_no, maths, science, english, attendence, comments, semester FROM student ORDER BY roll_no")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    
    students = []
    for row in rows:
        avg = (row[3] + row[4] + row[5]) / 3
        grade = get_grade(avg)
        status = "Pass" if avg >= 40 else "Fail"
        students.append({
            'id': row[0],
            'name': row[1],
            'roll_no': row[2],
            'maths': row[3],
            'science': row[4],
            'english': row[5],
            'attendence': row[6],
            'comments': row[7],
            'semester': row[8],
            'average': round(avg, 2),
            'grade': grade,
            'status': status
        })
    return students

def get_grade(average):
    """Assign letter grade based on average"""
    if average >= 90:
        return 'A+'
    elif average >= 80:
        return 'A'
    elif average >= 70:
        return 'B'
    elif average >= 60:
        return 'C'
    elif average >= 40:
        return 'D'
    else:
        return 'F'

# Authentication Routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, password, role FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()
        
        if user and check_password_hash(user[1], password):
            session['user_id'] = user[0]
            session['role'] = user[2]
            return redirect('/')
        else:
            return render_template('login.html', error='Invalid credentials')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# Main Routes
@app.route('/')
@login_required
def dashboard():
    students = get_all_students()
    if students:
        avg_marks = np.mean([s['average'] for s in students])
        avg_attendance = np.mean([s['attendence'] for s in students])
        topper = max(students, key=lambda x: x['average'])
        pass_count = len([s for s in students if s['status'] == 'Pass'])
        fail_count = len(students) - pass_count
        
        # Grade distribution
        grade_dist = {}
        for s in students:
            grade_dist[s['grade']] = grade_dist.get(s['grade'], 0) + 1
    else:
        avg_marks = 0
        avg_attendance = 0
        topper = None
        pass_count = 0
        fail_count = 0
        grade_dist = {}
    
    return render_template('dashboard.html', 
                         students=students,
                         avg_marks=round(avg_marks, 2),
                         avg_attendance=round(avg_attendance, 2),
                         topper=topper,
                         total_students=len(students),
                         pass_count=pass_count,
                         fail_count=fail_count,
                         grade_dist=grade_dist)

@app.route('/students')
@login_required
def students_page():
    students = get_all_students()
    return render_template('students.html', students=students)

@app.route('/analytics')
@login_required
def analytics():
    students = get_all_students()
    return render_template('analytics.html', students=json.dumps(students))

@app.route('/add-student', methods=['GET', 'POST'])
@login_required
def add_student():
    if request.method == 'POST':
        try:
            data = request.json
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO student (name, roll_no, maths, science, english, attendence, comments, semester)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (data['name'], data['roll_no'], data['maths'], data['science'], 
                  data['english'], data['attendence'], data.get('comments', ''), 1))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            return jsonify({'success': True, 'message': 'Student added successfully!'})
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 400
    
    return render_template('add_student.html')

@app.route('/edit-student/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    if request.method == 'POST':
        try:
            data = request.json
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE student 
                SET name=%s, roll_no=%s, maths=%s, science=%s, english=%s, attendence=%s, comments=%s
                WHERE id=%s
            """, (data['name'], data['roll_no'], data['maths'], data['science'],
                  data['english'], data['attendence'], data.get('comments', ''), student_id))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            return jsonify({'success': True, 'message': 'Student updated successfully!'})
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, roll_no, maths, science, english, attendence, comments FROM student WHERE id=%s", (student_id,))
    student = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if student:
        student_data = {
            'id': student[0],
            'name': student[1],
            'roll_no': student[2],
            'maths': student[3],
            'science': student[4],
            'english': student[5],
            'attendence': student[6],
            'comments': student[7]
        }
        return render_template('edit_student.html', student=student_data)
    return redirect('/students')

@app.route('/delete-student/<int:student_id>', methods=['DELETE'])
@login_required
def delete_student(student_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM student WHERE id = %s", (student_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'success': True, 'message': 'Student deleted successfully!'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 400

@app.route('/bulk-upload', methods=['GET', 'POST'])
@login_required
def bulk_upload():
    if request.method == 'POST':
        try:
            if 'file' not in request.files:
                return jsonify({'success': False, 'message': 'No file provided'}), 400
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({'success': False, 'message': 'No file selected'}), 400
            
            if file and (file.filename.endswith('.csv') or file.filename.endswith('.xlsx')):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                if filename.endswith('.csv'):
                    df = pd.read_csv(filepath)
                else:
                    df = pd.read_excel(filepath)
                
                # Normalize column names to avoid header variations
                df.columns = [str(col).strip().lower() for col in df.columns]
                if 'attendance' in df.columns and 'attendence' not in df.columns:
                    df.rename(columns={'attendance': 'attendence'}, inplace=True)
                
                required_columns = {'name', 'roll_no', 'maths', 'science', 'english', 'attendence'}
                missing_columns = required_columns - set(df.columns)
                if missing_columns:
                    os.remove(filepath)
                    return jsonify({
                        'success': False,
                        'message': 'Missing required columns: ' + ', '.join(sorted(missing_columns)) + '.\nPlease use headers: name, roll_no, maths, science, english, attendence (or attendance).'
                    }), 400
                
                conn = get_db_connection()
                cursor = conn.cursor()
                
                for idx, row in df.iterrows():
                    cursor.execute("""
                        INSERT INTO student (name, roll_no, maths, science, english, attendence, comments, semester)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    """, (
                        str(row['name']).strip(),
                        int(row['roll_no']),
                        int(row['maths']),
                        int(row['science']),
                        int(row['english']),
                        float(row['attendence']),
                        str(row['comments']).strip() if 'comments' in row.index and not pd.isna(row['comments']) else '',
                        1
                    ))
                
                conn.commit()
                cursor.close()
                conn.close()
                
                os.remove(filepath)
                return jsonify({'success': True, 'message': f'Successfully added {len(df)} students!'})
            else:
                return jsonify({'success': False, 'message': 'Invalid file format. Use CSV or Excel.'}), 400
        except Exception as e:
            return jsonify({'success': False, 'message': str(e)}), 400
    
    return render_template('bulk_upload.html')

@app.route('/export-pdf')
@login_required
def export_pdf():
    students = get_all_students()
    
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, topMargin=0.5*inch, bottomMargin=0.5*inch)
    elements = []
    
    # Title
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#1a3a52'),
        spaceAfter=6,
        alignment=1
    )
    elements.append(Paragraph("Student Performance Report", title_style))
    elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Summary Stats
    if students:
        avg_marks = round(np.mean([s['average'] for s in students]), 2)
        avg_attendance = round(np.mean([s['attendence'] for s in students]), 2)
        summary_data = [
            ['Total Students', f"{len(students)}"],
            ['Average Marks', f"{avg_marks}%"],
            ['Average Attendance', f"{avg_attendance}%"]
        ]
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f0f7')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.2*inch))
    
    # Student data table
    table_data = [['Roll No', 'Name', 'Maths', 'Science', 'English', 'Avg', 'Grade', 'Status']]
    
    for s in students:
        table_data.append([
            str(s['roll_no']),
            s['name'],
            str(s['maths']),
            str(s['science']),
            str(s['english']),
            str(s['average']),
            s['grade'],
            s['status']
        ])
    
    table = Table(table_data, colWidths=[0.8*inch, 1.2*inch, 0.7*inch, 0.8*inch, 0.8*inch, 0.7*inch, 0.6*inch, 0.7*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a3a52')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
    ]))
    
    elements.append(table)
    doc.build(elements)
    
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"student_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mimetype='application/pdf')

@app.route('/export-csv')
@login_required
def export_csv():
    students = get_all_students()
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Roll No', 'Name', 'Maths', 'Science', 'English', 'Average', 'Grade', 'Status', 'Attendance', 'Comments'])
    
    for s in students:
        writer.writerow([
            s['roll_no'],
            s['name'],
            s['maths'],
            s['science'],
            s['english'],
            s['average'],
            s['grade'],
            s['status'],
            s['attendence'],
            s['comments']
        ])
    
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        as_attachment=True,
        download_name=f"student_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mimetype='text/csv'
    )

# API Routes
@app.route('/api/chart-data')
@login_required
def get_chart_data():
    students = get_all_students()
    return jsonify({
        'names': [s['name'] for s in students],
        'average': [s['average'] for s in students],
        'maths': [s['maths'] for s in students],
        'science': [s['science'] for s in students],
        'english': [s['english'] for s in students],
        'attendence': [s['attendence'] for s in students],
        'grades': [s['grade'] for s in students]
    })

@app.route('/api/class-performance')
@login_required
def class_performance():
    students = get_all_students()
    if not students:
        return jsonify({'error': 'No students'}), 400
    
    return jsonify({
        'class_avg_maths': round(np.mean([s['maths'] for s in students]), 2),
        'class_avg_science': round(np.mean([s['science'] for s in students]), 2),
        'class_avg_english': round(np.mean([s['english'] for s in students]), 2),
        'pass_percentage': round(len([s for s in students if s['status'] == 'Pass']) / len(students) * 100, 2),
        'avg_attendance': round(np.mean([s['attendence'] for s in students]), 2)
    })

@app.route('/api/grade-distribution')
@login_required
def grade_distribution():
    students = get_all_students()
    grade_dist = {}
    for s in students:
        grade_dist[s['grade']] = grade_dist.get(s['grade'], 0) + 1
    
    return jsonify(grade_dist)

@app.route('/api/top-performers')
@login_required
def top_performers():
    students = get_all_students()
    top_5 = sorted(students, key=lambda x: x['average'], reverse=True)[:5]
    return jsonify(top_5)

@app.route('/api/bottom-performers')
@login_required
def bottom_performers():
    students = get_all_students()
    bottom_5 = sorted(students, key=lambda x: x['average'])[:5]
    return jsonify(bottom_5)

@app.route('/api/search-students')
@login_required
def search_students():
    query = request.args.get('q', '').lower()
    students = get_all_students()
    
    results = [s for s in students if query in s['name'].lower() or str(s['roll_no']).startswith(query)]
    return jsonify(results)

@app.errorhandler(404)
def not_found(e):
    return render_template('404.html'), 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)

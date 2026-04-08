from flask import Flask, render_template, request, redirect, url_for
import pyodbc

app = Flask(__name__)

def get_db_connection():
    conn_str = (
        "Driver={ODBC Driver 17 for SQL Server};"
        "Server=localhost\\SQLEXPRESS;"
        "Database=MyStudentApp;"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(conn_str)

def fetch_all(cursor):
    columns = [column[0] for column in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]

@app.route("/")
def home():
    return redirect(url_for('dashboard'))

#////LECTURERS////

@app.route('/lecturers')
def lecturers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Lecturer")
    lecturers = fetch_all(cursor)
    conn.close()
    return render_template('lecturers.html', lecturers=lecturers)

@app.route('/lecturers/add', methods=['GET', 'POST'])
def add_lecturer():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        department = request.form['department']
        email = request.form['email']
        office_number = request.form['office_number']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Lecturer (first_name, last_name, department, email, office_number)
            VALUES (?, ?, ?, ?, ?)
        """, (first_name, last_name, department, email, office_number))
        conn.commit()
        conn.close()
        return redirect(url_for('lecturers'))

    return render_template('add_lecturer.html')

@app.route('/lecturers/edit/<int:lecturer_id>', methods=['GET', 'POST'])
def edit_lecturer(lecturer_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        department = request.form['department']
        email = request.form['email']
        office_number = request.form['office_number']

        cursor.execute("""
            UPDATE Lecturer
            SET first_name=?, last_name=?, department=?, email=?, office_number=?
            WHERE lecturer_id=?
        """, (first_name, last_name, department, email, office_number, lecturer_id))
        conn.commit()
        conn.close()
        return redirect(url_for('lecturers'))

    cursor.execute("SELECT * FROM Lecturer WHERE lecturer_id=?", (lecturer_id,))
    lecturer = dict(zip([column[0] for column in cursor.description], cursor.fetchone()))
    conn.close()
    return render_template('edit_lecturer.html', lecturer=lecturer)

@app.route('/lecturers/delete/<int:lecturer_id>')
def delete_lecturer(lecturer_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Lecturer WHERE lecturer_id=?", (lecturer_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('lecturers'))

#////STUDENTS////

@app.route('/students')
def students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Student")
    students = fetch_all(cursor)
    conn.close()
    return render_template('students.html', students=students)

@app.route('/students/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        student_number = request.form['student_number']
        email = request.form['email']
        programme = request.form['programme']

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Student (first_name, last_name, student_number, email, programme)
            VALUES (?, ?, ?, ?, ?)
        """, (first_name, last_name, student_number, email, programme))
        conn.commit()
        conn.close()
        return redirect(url_for('students'))

    return render_template('add_student.html')

@app.route('/students/delete/<int:student_id>')
def delete_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Student WHERE student_id=?", (student_id,))
    conn.commit()
    conn.close()
    return redirect(url_for('students'))

#////APPPOINTMENTS////

@app.route('/appointments')
def appointments():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            a.appointment_id,
            s.first_name AS student_first_name,
            s.last_name AS student_last_name,
            l.first_name AS lecturer_first_name,
            l.last_name AS lecturer_last_name,
            a.appointment_date,
            a.appointment_time,
            a.purpose,
            a.status
        FROM Appointment a
        INNER JOIN Student s ON a.student_id = s.student_id
        INNER JOIN Lecturer l ON a.lecturer_id = l.lecturer_id
        ORDER BY a.appointment_date, a.appointment_time
    """)
    appointments = fetch_all(cursor)
    conn.close()
    return render_template('appointments.html', appointments=appointments)

@app.route('/appointments/<int:appointment_id>')
def appointment_details(appointment_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            a.appointment_id,
            s.first_name AS student_first_name,
            s.last_name AS student_last_name,
            l.first_name AS lecturer_first_name,
            l.last_name AS lecturer_last_name,
            a.appointment_date,
            a.appointment_time,
            a.purpose,
            a.status
        FROM Appointment a
        INNER JOIN Student s ON a.student_id = s.student_id
        INNER JOIN Lecturer l ON a.lecturer_id = l.lecturer_id
        WHERE a.appointment_id = ?
    """, (appointment_id,))
    appointment = dict(zip([column[0] for column in cursor.description], cursor.fetchone()))
    conn.close()
    return render_template('appointment_details.html', appointment=appointment)

@app.route('/appointments/add', methods=['GET', 'POST'])
def add_appointment():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        student_id = request.form['student_id']
        lecturer_id = request.form['lecturer_id']
        appointment_date = request.form['appointment_date']
        appointment_time = request.form['appointment_time']
        purpose = request.form['purpose']
        status = request.form['status']

        cursor.execute("""
            INSERT INTO Appointment (student_id, lecturer_id, appointment_date, appointment_time, purpose, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (student_id, lecturer_id, appointment_date, appointment_time, purpose, status))
        conn.commit()
        conn.close()
        return redirect(url_for('appointments'))

    cursor.execute("SELECT student_id, first_name, last_name FROM Student")
    students = fetch_all(cursor)

    cursor.execute("SELECT lecturer_id, first_name, last_name FROM Lecturer")
    lecturers = fetch_all(cursor)

    conn.close()
    return render_template('add_appointment.html', students=students, lecturers=lecturers)

#///DASHBOARD///

@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM Lecturer")
    total_lecturers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Student")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Appointment")
    total_appointments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Appointment WHERE status = 'Pending'")
    pending_appointments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Appointment WHERE status = 'Approved'")
    approved_appointments = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Appointment WHERE status = 'Cancelled'")
    cancelled_appointments = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        total_lecturers=total_lecturers,
        total_students=total_students,
        total_appointments=total_appointments,
        pending_appointments=pending_appointments,
        approved_appointments=approved_appointments,
        cancelled_appointments=cancelled_appointments
    )

if __name__ == "__main__":
    app.run(debug=True)

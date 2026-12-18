
from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "hospital_secret_key_123"


# Database Connection
def get_db_connection():
    conn = sqlite3.connect("hospital.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create Tables
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            disease TEXT
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            doctor_name TEXT NOT NULL,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT,
            phone TEXT
        )
    """)

    conn.commit()
    conn.close()


create_table()


# Login Required
@app.before_request
def require_login():
    allowed_routes = ['login', 'static']

    if request.endpoint not in allowed_routes:
        if not session.get('logged_in'):
            return redirect('/login')


# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        if username == 'admin' and password == 'admin123':
            session.clear()
            session['logged_in'] = True
            return redirect('/')

        return "Invalid username or password!"

    return render_template('login.html')


# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# Home Page
@app.route('/')
def home():
    conn = get_db_connection()

    patients = conn.execute(
        "SELECT * FROM patients ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template('patients.html', patients=patients)


# Dashboard
@app.route('/dashboard')
def dashboard():
    conn = get_db_connection()

    total_patients = conn.execute(
        "SELECT COUNT(*) FROM patients"
    ).fetchone()[0]

    male_patients = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE gender='Male'"
    ).fetchone()[0]

    female_patients = conn.execute(
        "SELECT COUNT(*) FROM patients WHERE gender='Female'"
    ).fetchone()[0]

    recent_patients = conn.execute(
        "SELECT * FROM patients ORDER BY id DESC LIMIT 5"
    ).fetchall()

    conn.close()

    return render_template(
        'dashboard.html',
        total_patients=total_patients,
        male_patients=male_patients,
        female_patients=female_patients,
        recent_patients=recent_patients
    )


# Register Patient
@app.route('/register', methods=['POST'])
def register():
    name = request.form.get('name', '').strip()
    age = request.form.get('age', '')
    gender = request.form.get('gender', '')
    phone = request.form.get('phone', '')
    disease = request.form.get('disease', '')

    if not name:
        return "Patient name is required!"

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO patients (name, age, gender, phone, disease)
        VALUES (?, ?, ?, ?, ?)
    """, (name, age, gender, phone, disease))

    conn.commit()
    conn.close()

    return redirect('/')


# Search Patient
@app.route('/search', methods=['POST'])
def search():
    search_name = request.form.get('searchName', '')

    conn = get_db_connection()

    patients = conn.execute(
        "SELECT * FROM patients WHERE name LIKE ?",
        ('%' + search_name + '%',)
    ).fetchall()

    conn.close()

    return render_template('patients.html', patients=patients)


# Show All Patients
@app.route('/showall')
def showall():
    return redirect('/')


# Delete Patient
@app.route('/delete', methods=['POST'])
def delete():
    patient_id = request.form.get('patient_id')

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM patients WHERE id=?",
        (patient_id,)
    )

    conn.commit()
    conn.close()

    return redirect('/')


# Edit Patient
@app.route('/edit/<int:patient_id>')
def edit(patient_id):
    conn = get_db_connection()

    patient = conn.execute(
        "SELECT * FROM patients WHERE id=?",
        (patient_id,)
    ).fetchone()

    conn.close()

    if patient is None:
        return "Patient not found!"

    return render_template('edit.html', patient=patient)


# Update Patient
@app.route('/update', methods=['POST'])
def update():
    patient_id = request.form.get('patient_id')
    name = request.form.get('name', '').strip()
    age = request.form.get('age', '')
    gender = request.form.get('gender', '')
    phone = request.form.get('phone', '')
    disease = request.form.get('disease', '')

    if not name:
        return "Patient name is required!"

    conn = get_db_connection()

    conn.execute("""
        UPDATE patients
        SET name=?, age=?, gender=?, phone=?, disease=?
        WHERE id=?
    """, (name, age, gender, phone, disease, patient_id))

    conn.commit()
    conn.close()

    return redirect('/')


# Appointments
@app.route('/appointments')
def appointments():
    conn = get_db_connection()

    all_appointments = conn.execute(
        "SELECT * FROM appointments ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        'appointment.html',
        appointments=all_appointments
    )


# Book Appointment
@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    patient_name = request.form.get('patient_name', '').strip()
    doctor_name = request.form.get('doctor_name', '').strip()
    appointment_date = request.form.get('appointment_date', '')
    appointment_time = request.form.get('appointment_time', '')

    if not all([patient_name, doctor_name, appointment_date, appointment_time]):
        return "Please fill all appointment details!"

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO appointments
        (patient_name, doctor_name, appointment_date, appointment_time)
        VALUES (?, ?, ?, ?)
    """, (patient_name, doctor_name, appointment_date, appointment_time))

    conn.commit()
    conn.close()

    return redirect('/appointments')


# Delete Appointment
@app.route('/delete_appointment', methods=['POST'])
def delete_appointment():
    appointment_id = request.form.get('appointment_id')

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM appointments WHERE id=?",
        (appointment_id,)
    )

    conn.commit()
    conn.close()

    return redirect('/appointments')


# Doctors
@app.route('/doctors')
def doctors():
    conn = get_db_connection()

    all_doctors = conn.execute(
        "SELECT * FROM doctors ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template(
        'doctor.html',
        doctors=all_doctors
    )


# Add Doctor
@app.route('/add_doctor', methods=['POST'])
def add_doctor():
    name = request.form.get('name', '').strip()
    specialization = request.form.get('specialization', '')
    phone = request.form.get('phone', '')

    if not name:
        return "Doctor name is required!"

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO doctors (name, specialization, phone)
        VALUES (?, ?, ?)
    """, (name, specialization, phone))

    conn.commit()
    conn.close()

    return redirect('/doctors')


# Delete Doctor
@app.route('/delete_doctor', methods=['POST'])
def delete_doctor():
    doctor_id = request.form.get('doctor_id')

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM doctors WHERE id=?",
        (doctor_id,)
    )

    conn.commit()
    conn.close()

    return redirect('/doctors')


# Run Flask App
if __name__ == '__main__':
    app.run(debug=True)

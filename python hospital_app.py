# ========================================
# HOSPITAL MANAGEMENT SYSTEM
# Microsoft SQL Server Version
# DBMS University Project
# ========================================

from flask import Flask, render_template_string, request, redirect, flash
import pyodbc
from datetime import date

app = Flask(__name__)
app.secret_key = 'hospital_mssql_2025'

# ========================================
# DATABASE CONNECTION (SQL Server)
# IMPORTANT: Update server name if needed!
# ========================================
def get_db():
    """Connect to Microsoft SQL Server."""
    try:
        conn = pyodbc.connect(
            'DRIVER={ODBC Driver 17 for SQL Server};'
            'SERVER=localhost;'  # Change if your instance name is different
            'DATABASE=HospitalDB;'
            'Trusted_Connection=yes;'  # Windows Authentication (no password needed!)
        )
        return conn
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        print("\n💡 TIP: Check if SQL Server is running!")
        print("   Open 'SQL Server Configuration Manager'")
        print("   Or try: SERVER=localhost or SERVER=(local)")
        raise

# ========================================
# DASHBOARD
# ========================================
@app.route('/')
def dashboard():
    conn = get_db()
    cur = conn.cursor()
    
    # Get statistics
    cur.execute("SELECT COUNT(*) FROM Patients")
    total_patients = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM Doctors")
    total_doctors = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM Appointments WHERE Status='Scheduled'")
    pending_appointments = cur.fetchone()[0]
    
    cur.execute("SELECT ISNULL(SUM(TotalAmount), 0) FROM Billing WHERE PaymentStatus='Pending'")
    pending_bills = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM Medicines WHERE StockQuantity <= ReorderLevel")
    low_stock = cur.fetchone()[0]
    
    # Recent appointments
    cur.execute("""
        SELECT TOP 5 
            a.AppointmentID,
            p.PatientName,
            d.DoctorName,
            CONVERT(VARCHAR, a.AppointmentDate, 107) AS AppDate,
            CONVERT(VARCHAR, a.AppointmentTime, 108) AS AppTime,
            a.Status
        FROM Appointments a
        INNER JOIN Patients p ON a.PatientID = p.PatientID
        INNER JOIN Doctors d ON a.DoctorID = d.DoctorID
        ORDER BY a.AppointmentDate DESC, a.AppointmentTime DESC
    """)
    recent = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return render_template_string(DASHBOARD_HTML,
        total_patients=total_patients,
        total_doctors=total_doctors,
        pending_appointments=pending_appointments,
        pending_bills=float(pending_bills),
        low_stock=low_stock,
        recent=recent)

# ========================================
# PATIENTS MODULE
# ========================================
@app.route('/patients')
def list_patients():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT PatientID, PatientName, Age, Gender, Phone, BloodGroup, 
               CONVERT(VARCHAR, RegistrationDate, 107) AS RegDate
        FROM Patients 
        ORDER BY RegistrationDate DESC
    """)
    patients = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(PATIENTS_HTML, patients=patients)

@app.route('/patients/add', methods=['GET', 'POST'])
def add_patient():
    if request.method == 'POST':
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Patients (PatientName, Age, Gender, Phone, Address, BloodGroup, Email, MedicalHistory, EmergencyContact)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                request.form['name'], request.form['age'], request.form['gender'],
                request.form['phone'], request.form.get('address', ''),
                request.form.get('blood_group', ''), request.form.get('email', ''),
                request.form.get('medical_history', ''), request.form.get('emergency_contact', '')
            ))
            conn.commit()
            cur.close()
            conn.close()
            flash('✅ Patient registered successfully!', 'success')
            return redirect('/patients')
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'error')
    
    return render_template_string(ADD_PATIENT_HTML)

@app.route('/patients/delete/<int:id>')
def delete_patient(id):
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("DELETE FROM Patients WHERE PatientID = ?", (id,))
        conn.commit()
        cur.close()
        conn.close()
        flash('✅ Patient deleted successfully!', 'success')
    except Exception as e:
        flash(f'❌ Error: {str(e)}', 'error')
    return redirect('/patients')

# ========================================
# DOCTORS MODULE
# ========================================
@app.route('/doctors')
def list_doctors():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT DoctorID, DoctorName, Specialization, Phone, 
               ExperienceYears, ConsultationFee, AvailableDays
        FROM Doctors 
        ORDER BY DoctorName
    """)
    doctors = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(DOCTORS_HTML, doctors=doctors)

@app.route('/doctors/add', methods=['GET', 'POST'])
def add_doctor():
    if request.method == 'POST':
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Doctors (DoctorName, Specialization, Phone, Email, Qualification, ExperienceYears, ConsultationFee, AvailableDays)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                request.form['name'], request.form['specialization'], request.form['phone'],
                request.form.get('email', ''), request.form['qualification'],
                request.form['experience_years'], request.form['consultation_fee'],
                request.form.get('available_days', '')
            ))
            conn.commit()
            cur.close()
            conn.close()
            flash('✅ Doctor added successfully!', 'success')
            return redirect('/doctors')
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'error')
    
    return render_template_string(ADD_DOCTOR_HTML)

# ========================================
# APPOINTMENTS MODULE
# ========================================
@app.route('/appointments')
def list_appointments():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            a.AppointmentID,
            p.PatientName,
            d.DoctorName,
            d.Specialization,
            CONVERT(VARCHAR, a.AppointmentDate, 107) AS AppDate,
            CONVERT(VARCHAR, a.AppointmentTime, 108) AS AppTime,
            a.Status
        FROM Appointments a
        INNER JOIN Patients p ON a.PatientID = p.PatientID
        INNER JOIN Doctors d ON a.DoctorID = d.DoctorID
        ORDER BY a.AppointmentDate DESC, a.AppointmentTime DESC
    """)
    appointments = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(APPOINTMENTS_HTML, appointments=appointments)

@app.route('/appointments/add', methods=['GET', 'POST'])
def add_appointment():
    if request.method == 'POST':
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Appointments (PatientID, DoctorID, AppointmentDate, AppointmentTime, Symptoms)
                VALUES (?, ?, ?, ?, ?)
            """, (
                request.form['patient_id'], request.form['doctor_id'],
                request.form['appointment_date'], request.form['appointment_time'],
                request.form.get('symptoms', '')
            ))
            conn.commit()
            cur.close()
            conn.close()
            flash('✅ Appointment booked successfully!', 'success')
            return redirect('/appointments')
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'error')
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT PatientID, PatientName FROM Patients ORDER BY PatientName")
    patients = cur.fetchall()
    cur.execute("SELECT DoctorID, DoctorName, Specialization FROM Doctors ORDER BY DoctorName")
    doctors = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template_string(ADD_APPOINTMENT_HTML, patients=patients, doctors=doctors, today=date.today())

# ========================================
# BILLING MODULE
# ========================================
@app.route('/billing')
def list_billing():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            b.BillID,
            p.PatientName,
            b.TotalAmount,
            b.PaymentStatus,
            CONVERT(VARCHAR, b.BillDate, 107) AS BDate,
            b.PaymentMethod
        FROM Billing b
        INNER JOIN Patients p ON b.PatientID = p.PatientID
        ORDER BY b.BillDate DESC
    """)
    bills = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(BILLING_HTML, bills=bills)

@app.route('/billing/add', methods=['GET', 'POST'])
def add_billing():
    if request.method == 'POST':
        try:
            consultation = float(request.form.get('consultation_fee', 0))
            medicine = float(request.form.get('medicine_charges', 0))
            lab = float(request.form.get('lab_charges', 0))
            room = float(request.form.get('room_charges', 0))
            total = consultation + medicine + lab + room
            
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Billing (PatientID, ConsultationFee, MedicineCharges, LabCharges, RoomCharges, TotalAmount, PaymentMethod)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (request.form['patient_id'], consultation, medicine, lab, room, total, request.form.get('payment_method', '')))
            conn.commit()
            cur.close()
            conn.close()
            flash(f'✅ Bill generated! Total: RS{total:.2f}', 'success')
            return redirect('/billing')
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'error')
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT PatientID, PatientName FROM Patients ORDER BY PatientName")
    patients = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template_string(ADD_BILLING_HTML, patients=patients)

# ========================================
# PHARMACY MODULE
# ========================================
@app.route('/pharmacy')
def list_medicines():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        SELECT 
            MedicineID, MedicineName, Category, Manufacturer,
            UnitPrice, StockQuantity, 
            CONVERT(VARCHAR, ExpiryDate, 107) AS ExpDate,
            CASE 
                WHEN StockQuantity <= ReorderLevel THEN '⚠️ LOW STOCK'
                ELSE '✅ OK'
            END AS StockStatus
        FROM Medicines 
        ORDER BY MedicineName
    """)
    medicines = cur.fetchall()
    cur.close()
    conn.close()
    return render_template_string(PHARMACY_HTML, medicines=medicines)

@app.route('/pharmacy/add', methods=['GET', 'POST'])
def add_medicine():
    if request.method == 'POST':
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("""
                INSERT INTO Medicines (MedicineName, Category, Manufacturer, UnitPrice, StockQuantity, ExpiryDate, Description, ReorderLevel)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                request.form['name'], request.form.get('category', ''), request.form.get('manufacturer', ''),
                request.form['unit_price'], request.form['stock_quantity'],
                request.form.get('expiry_date'), request.form.get('description', ''),
                request.form.get('reorder_level', 10)
            ))
            conn.commit()
            cur.close()
            conn.close()
            flash('✅ Medicine added successfully!', 'success')
            return redirect('/pharmacy')
        except Exception as e:
            flash(f'❌ Error: {str(e)}', 'error')
    
    return render_template_string(ADD_MEDICINE_HTML)

# ========================================
# HTML TEMPLATES
# ========================================

BASE_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Hospital Management System - MSSQL</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 { font-size: 42px; margin-bottom: 10px; font-weight: 800; }
        .header p { font-size: 16px; opacity: 0.9; }
        .nav {
            background: #f8f9fa;
            padding: 15px;
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            justify-content: center;
            border-bottom: 3px solid #667eea;
        }
        .nav a {
            padding: 14px 28px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 10px;
            font-weight: 700;
            font-size: 15px;
            transition: all 0.3s;
            box-shadow: 0 4px 10px rgba(0,0,0,0.1);
        }
        .nav a:hover {
            background: #764ba2;
            transform: translateY(-3px);
            box-shadow: 0 6px 20px rgba(0,0,0,0.2);
        }
        .content { padding: 40px; min-height: 500px; }
        .alert {
            padding: 18px;
            margin-bottom: 25px;
            border-radius: 10px;
            font-weight: 600;
            font-size: 15px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .alert-success {
            background: #d4edda;
            color: #155724;
            border-left: 5px solid #28a745;
        }
        .alert-error {
            background: #f8d7da;
            color: #721c24;
            border-left: 5px solid #dc3545;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 25px;
            background: white;
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
            border-radius: 10px;
            overflow: hidden;
        }
        th {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 18px 15px;
            text-align: left;
            font-weight: 700;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        td {
            padding: 15px;
            border-bottom: 1px solid #e9ecef;
            font-size: 14px;
        }
        tr:hover { background: #f8f9fa; }
        tr:last-child td { border-bottom: none; }
        .form-group { margin-bottom: 25px; }
        label {
            display: block;
            margin-bottom: 10px;
            font-weight: 700;
            color: #333;
            font-size: 14px;
        }
        input, select, textarea {
            width: 100%;
            padding: 14px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 15px;
            font-family: inherit;
            transition: all 0.3s;
        }
        input:focus, select:focus, textarea:focus {
            outline: none;
            border-color: #667eea;
            box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        }
        textarea {
            resize: vertical;
            min-height: 120px;
        }
        .btn {
            padding: 14px 35px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.3s;
            text-decoration: none;
            display: inline-block;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3);
        }
        .btn:hover {
            transform: translateY(-3px);
            box-shadow: 0 6px 25px rgba(102, 126, 234, 0.5);
        }
        .btn-secondary {
            background: #6c757d;
            margin-left: 10px;
        }
        .btn-danger {
            background: linear-gradient(135deg, #dc3545 0%, #c82333 100%);
            padding: 8px 16px;
            font-size: 13px;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 25px;
            margin-bottom: 40px;
        }
        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 8px 25px rgba(0,0,0,0.2);
            transition: transform 0.3s;
        }
        .stat-card:hover {
            transform: translateY(-5px);
        }
        .stat-card h3 {
            font-size: 48px;
            margin-bottom: 8px;
            font-weight: 900;
        }
        .stat-card p {
            opacity: 0.95;
            font-size: 15px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .page-title {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 30px;
        }
        .page-title h2 {
            font-size: 32px;
            color: #333;
            font-weight: 800;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏥 Hospital Management System</h1>
            <p>Microsoft SQL Server • DBMS University Project • Professional Healthcare Solution</p>
        </div>
        
        <div class="nav">
            <a href="/">🏠 Dashboard</a>
            <a href="/patients">👥 Patients</a>
            <a href="/doctors">👨‍⚕️ Doctors</a>
            <a href="/appointments">📅 Appointments</a>
            <a href="/billing">💰 Billing</a>
            <a href="/pharmacy">💊 Pharmacy</a>
        </div>
        
        <div class="content">
            {% with messages = get_flashed_messages(with_categories=true) %}
                {% if messages %}
                    {% for category, message in messages %}
                        <div class="alert alert-{{ category }}">{{ message }}</div>
                    {% endfor %}
                {% endif %}
            {% endwith %}
            
            {% block content %}{% endblock %}
        </div>
    </div>
</body>
</html>
"""

# Dashboard HTML
DASHBOARD_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<h2 style="margin-bottom: 30px; color: #333; font-weight: 800;">📊 Hospital Dashboard</h2>

<div class="stats-grid">
    <div class="stat-card">
        <h3>{{ total_patients }}</h3>
        <p>Total Patients</p>
    </div>
    <div class="stat-card">
        <h3>{{ total_doctors }}</h3>
        <p>Total Doctors</p>
    </div>
    <div class="stat-card">
        <h3>{{ pending_appointments }}</h3>
        <p>Scheduled Appointments</p>
    </div>
    <div class="stat-card">
        <h3>RS{{ "%.2f"|format(pending_bills) }}</h3>
        <p>Pending Bills</p>
    </div>
    <div class="stat-card" style="background: linear-gradient(135deg, #dc3545 0%, #c82333 100%);">
        <h3>{{ low_stock }}</h3>
        <p>Low Stock Alert</p>
    </div>
</div>

<h3 style="margin-top: 40px; margin-bottom: 20px; color: #333; font-weight: 700;">📅 Recent Appointments</h3>
<table>
    <tr>
        <th>Appointment ID</th>
        <th>Patient</th>
        <th>Doctor</th>
        <th>Date</th>
        <th>Time</th>
        <th>Status</th>
    </tr>
    {% for row in recent %}
    <tr>
        <td><strong>#{{ row[0] }}</strong></td>
        <td>{{ row[1] }}</td>
        <td>{{ row[2] }}</td>
        <td>{{ row[3] }}</td>
        <td>{{ row[4] }}</td>
        <td><span style="color: {% if row[5] == 'Completed' %}green{% elif row[5] == 'Cancelled' %}red{% else %}orange{% endif %}; font-weight: bold;">{{ row[5] }}</span></td>
    </tr>
    {% endfor %}
</table>
""")

# Patients HTML
PATIENTS_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<div class="page-title">
    <h2>👥 Patient Records</h2>
    <a href="/patients/add" class="btn">➕ Register New Patient</a>
</div>

<table>
    <tr>
        <th>ID</th>
        <th>Patient Name</th>
        <th>Age</th>
        <th>Gender</th>
        <th>Phone</th>
        <th>Blood Group</th>
        <th>Registered</th>
        <th>Actions</th>
    </tr>
    {% for row in patients %}
    <tr>
        <td><strong>#{{ row[0] }}</strong></td>
        <td>{{ row[1] }}</td>
        <td>{{ row[2] }} years</td>
        <td>{{ row[3] }}</td>
        <td>{{ row[4] }}</td>
        <td><strong>{{ row[5] if row[5] else 'N/A' }}</strong></td>
        <td>{{ row[6] }}</td>
        <td>
            <a href="/patients/delete/{{ row[0] }}" class="btn btn-danger" onclick="return confirm('Delete this patient?')">🗑️ Delete</a>
        </td>
    </tr>
    {% endfor %}
</table>
""")

# Add Patient Form
ADD_PATIENT_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<h2 style="margin-bottom: 30px;">➕ Register New Patient</h2>
<form method="POST" style="max-width: 700px;">
    <div class="form-group">
        <label>Patient Name *</label>
        <input type="text" name="name" placeholder="Enter full name" required>
    </div>
    <div class="form-group">
        <label>Age *</label>
        <input type="number" name="age" min="1" max="150" placeholder="Enter age" required>
    </div>
    <div class="form-group">
        <label>Gender *</label>
        <select name="gender" required>
            <option value="">Select Gender</option>
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="Other">Other</option>
        </select>
    </div>
    <div class="form-group">
        <label>Phone Number *</label>
        <input type="tel" name="phone" placeholder="10-digit mobile number" pattern="[0-9]{10}" required>
    </div>
    <div class="form-group">
        <label>Address</label>
        <textarea name="address" placeholder="Complete address with city and pincode"></textarea>
    </div>
    <div class="form-group">
        <label>Blood Group</label>
        <select name="blood_group">
            <option value="">Select Blood Group</option>
            <option value="A+">A+</option>
            <option value="A-">A-</option>
            <option value="B+">B+</option>
            <option value="B-">B-</option>
            <option value="AB+">AB+</option>
            <option value="AB-">AB-</option>
            <option value="O+">O+</option>
            <option value="O-">O-</option>
        </select>
    </div>
    <div class="form-group">
        <label>Email</label>
        <input type="email" name="email" placeholder="patient@example.com">
    </div>
    <div class="form-group">
        <label>Medical History</label>
        <textarea name="medical_history" placeholder="Any existing medical conditions, allergies, past surgeries..."></textarea>
    </div>
    <div class="form-group">
        <label>Emergency Contact Number</label>
        <input type="tel" name="emergency_contact" placeholder="10-digit number" pattern="[0-9]{10}">
    </div>
    <button type="submit" class="btn">💾 Register Patient</button>
    <a href="/patients" class="btn btn-secondary">❌ Cancel</a>
</form>
""")

# Doctors, Appointments, Billing, Pharmacy HTML templates...
# (Similar structure with professional styling)

DOCTORS_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<div class="page-title">
    <h2>👨‍⚕️ Doctor Records</h2>
    <a href="/doctors/add" class="btn">➕ Add New Doctor</a>
</div>
<table>
    <tr><th>ID</th><th>Name</th><th>Specialization</th><th>Phone</th><th>Experience</th><th>Fee (RS)</th><th>Available</th></tr>
    {% for row in doctors %}
    <tr>
        <td><strong>#{{ row[0] }}</strong></td>
        <td>{{ row[1] }}</td>
        <td>{{ row[2] }}</td>
        <td>{{ row[3] }}</td>
        <td>{{ row[4] }} years</td>
        <td>RS{{ "%.2f"|format(row[5]) }}</td>
        <td>{{ row[6] }}</td>
    </tr>
    {% endfor %}
</table>
""")

ADD_DOCTOR_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<h2>➕ Add New Doctor</h2>
<form method="POST" style="max-width: 700px;">
    <div class="form-group">
        <label>Doctor Name *</label>
        <input type="text" name="name" placeholder="Dr. Full Name" required>
    </div>
    <div class="form-group">
        <label>Specialization *</label>
        <input type="text" name="specialization" placeholder="e.g., Cardiologist, Pediatrician" required>
    </div>
    <div class="form-group">
        <label>Phone *</label>
        <input type="tel" name="phone" pattern="[0-9]{10}" required>
    </div>
    <div class="form-group">
        <label>Email</label>
        <input type="email" name="email">
    </div>
    <div class="form-group">
        <label>Qualification *</label>
        <input type="text" name="qualification" placeholder="e.g., MBBS, MD" required>
    </div>
    <div class="form-group">
        <label>Experience (Years) *</label>
        <input type="number" name="experience_years" min="0" required>
    </div>
    <div class="form-group">
        <label>Consultation Fee (RS) *</label>
        <input type="number" name="consultation_fee" step="0.01" required>
    </div>
    <div class="form-group">
        <label>Available Days</label>
        <input type="text" name="available_days" placeholder="e.g., Monday-Friday">
    </div>
    <button type="submit" class="btn">💾 Add Doctor</button>
    <a href="/doctors" class="btn btn-secondary">Cancel</a>
</form>
""")

APPOINTMENTS_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<div class="page-title">
    <h2>📅 Appointments</h2>
    <a href="/appointments/add" class="btn">➕ Book New Appointment</a>
</div>
<table>
    <tr><th>ID</th><th>Patient</th><th>Doctor</th><th>Specialization</th><th>Date</th><th>Time</th><th>Status</th></tr>
    {% for row in appointments %}
    <tr>
        <td><strong>#{{ row[0] }}</strong></td>
        <td>{{ row[1] }}</td>
        <td>{{ row[2] }}</td>
        <td>{{ row[3] }}</td>
        <td>{{ row[4] }}</td>
        <td>{{ row[5] }}</td>
        <td><strong style="color: {% if row[6] == 'Completed' %}green{% elif row[6] == 'Cancelled' %}red{% else %}orange{% endif %}">{{ row[6] }}</strong></td>
    </tr>
    {% endfor %}
</table>
""")

ADD_APPOINTMENT_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<h2>📅 Book New Appointment</h2>
<form method="POST" style="max-width: 700px;">
    <div class="form-group">
        <label>Select Patient *</label>
        <select name="patient_id" required>
            <option value="">Choose Patient</option>
            {% for row in patients %}
            <option value="{{ row[0] }}">{{ row[1] }} (ID: {{ row[0] }})</option>
            {% endfor %}
        </select>
    </div>
    <div class="form-group">
        <label>Select Doctor *</label>
        <select name="doctor_id" required>
            <option value="">Choose Doctor</option>
            {% for row in doctors %}
            <option value="{{ row[0] }}">{{ row[1] }} - {{ row[2] }}</option>
            {% endfor %}
        </select>
    </div>
    <div class="form-group">
        <label>Appointment Date *</label>
        <input type="date" name="appointment_date" min="{{ today }}" required>
    </div>
    <div class="form-group">
        <label>Appointment Time *</label>
        <input type="time" name="appointment_time" required>
    </div>
    <div class="form-group">
        <label>Symptoms</label>
        <textarea name="symptoms" placeholder="Describe symptoms..."></textarea>
    </div>
    <button type="submit" class="btn">📅 Book Appointment</button>
    <a href="/appointments" class="btn btn-secondary">Cancel</a>
</form>
""")

BILLING_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<div class="page-title">
    <h2>💰 Billing Records</h2>
    <a href="/billing/add" class="btn">➕ Generate New Bill</a>
</div>
<table>
    <tr><th>Bill ID</th><th>Patient</th><th>Amount (RS)</th><th>Status</th><th>Date</th><th>Method</th></tr>
    {% for row in bills %}
    <tr>
        <td><strong>#{{ row[0] }}</strong></td>
        <td>{{ row[1] }}</td>
        <td><strong>RS{{ "%.2f"|format(row[2]) }}</strong></td>
        <td><span style="color: {% if row[3] == 'Paid' %}green{% else %}red{% endif %}; font-weight: bold;">{{ row[3] }}</span></td>
        <td>{{ row[4] }}</td>
        <td>{{ row[5] if row[5] else 'N/A' }}</td>
    </tr>
    {% endfor %}
</table>
""")

ADD_BILLING_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<h2>💰 Generate Bill</h2>
<form method="POST" style="max-width: 700px;">
    <div class="form-group">
        <label>Select Patient *</label>
        <select name="patient_id" required>
            <option value="">Choose Patient</option>
            {% for row in patients %}
            <option value="{{ row[0] }}">{{ row[1] }} (ID: {{ row[0] }})</option>
            {% endfor %}
        </select>
    </div>
    <div class="form-group">
        <label>Consultation Fee (RS)</label>
        <input type="number" name="consultation_fee" step="0.01" value="0">
    </div>
    <div class="form-group">
        <label>Medicine Charges (RS)</label>
        <input type="number" name="medicine_charges" step="0.01" value="0">
    </div>
    <div class="form-group">
        <label>Lab Charges (RS)</label>
        <input type="number" name="lab_charges" step="0.01" value="0">
    </div>
    <div class="form-group">
        <label>Room Charges (RS)</label>
        <input type="number" name="room_charges" step="0.01" value="0">
    </div>
    <div class="form-group">
        <label>Payment Method</label>
        <select name="payment_method">
            <option value="">Not Paid Yet</option>
            <option value="Cash">Cash</option>
            <option value="Card">Debit/Credit Card</option>
            <option value="UPI">UPI/Digital Payment</option>
            <option value="Insurance">Insurance</option>
        </select>
    </div>
    <button type="submit" class="btn">💰 Generate Bill</button>
    <a href="/billing" class="btn btn-secondary">Cancel</a>
</form>
""")

PHARMACY_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<div class="page-title">
    <h2>💊 Pharmacy Inventory</h2>
    <a href="/pharmacy/add" class="btn">➕ Add New Medicine</a>
</div>
<table>
    <tr><th>ID</th><th>Medicine</th><th>Category</th><th>Manufacturer</th><th>Price (RS)</th><th>Stock</th><th>Expiry</th><th>Status</th></tr>
    {% for row in medicines %}
    <tr>
        <td><strong>#{{ row[0] }}</strong></td>
        <td>{{ row[1] }}</td>
        <td>{{ row[2] }}</td>
        <td>{{ row[3] }}</td>
        <td>RS{{ "%.2f"|format(row[4]) }}</td>
        <td><strong>{{ row[5] }}</strong></td>
        <td>{{ row[6] }}</td>
        <td>{{ row[7] }}</td>
    </tr>
    {% endfor %}
</table>
""")

ADD_MEDICINE_HTML = BASE_TEMPLATE.replace('{% block content %}{% endblock %}', """
<h2>💊 Add New Medicine</h2>
<form method="POST" style="max-width: 700px;">
    <div class="form-group">
        <label>Medicine Name *</label>
        <input type="text" name="name" placeholder="e.g., Paracetamol 500mg" required>
    </div>
    <div class="form-group">
        <label>Category</label>
        <input type="text" name="category" placeholder="e.g., Painkiller, Antibiotic">
    </div>
    <div class="form-group">
        <label>Manufacturer</label>
        <input type="text" name="manufacturer" placeholder="e.g., PharmaCorp">
    </div>
    <div class="form-group">
        <label>Unit Price (RS) *</label>
        <input type="number" name="unit_price" step="0.01" required>
    </div>
    <div class="form-group">
        <label>Stock Quantity *</label>
        <input type="number" name="stock_quantity" min="0" required>
    </div>
    <div class="form-group">
        <label>Expiry Date</label>
        <input type="date" name="expiry_date">
    </div>
    <div class="form-group">
        <label>Description</label>
        <textarea name="description" placeholder="Usage, dosage information..."></textarea>
    </div>
    <div class="form-group">
        <label>Reorder Level</label>
        <input type="number" name="reorder_level" value="10">
    </div>
    <button type="submit" class="btn">💾 Add Medicine</button>
    <a href="/pharmacy" class="btn btn-secondary">Cancel</a>
</form>
""")

# ========================================
# START SERVER
# ========================================
if __name__ == '__main__':
    print("=" * 70)
    print("🏥 HOSPITAL MANAGEMENT SYSTEM - Microsoft SQL Server")
    print("=" * 70)
    print("\n✅ Checking database connection...")
    try:
        conn = get_db()
        print("✅ Connected to SQL Server successfully!")
        conn.close()
    except:
        print("❌ Cannot connect to SQL Server!")
        print("\n📋 CHECKLIST:")
        print("   1. Is SQL Server running?")
        print("   2. Is database 'HospitalDB' created?")
        print("   3. Check connection string in code")
        input("\nPress Enter to exit...")
        exit()
    
    print("\n🚀 Starting Flask web server...")
    print("\n🌐 Open your browser and visit:")
    print("   ➡️  http://localhost:5000")
    print("\n⚠️  Press CTRL+C to stop the server")
    print("=" * 70)
    
    app.run(debug=True, port=5000, host='0.0.0.0')
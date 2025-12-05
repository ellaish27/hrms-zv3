from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), nullable=False)  # admin, hr, employee
    failed_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    department_id = db.Column(db.Integer, db.ForeignKey('department.id'))
    position = db.Column(db.String(50))
    hire_date = db.Column(db.Date, nullable=False)
    salary = db.Column(db.String(255))  # Encrypted
    nin = db.Column(db.String(255))  # Encrypted National Insurance Number
    status = db.Column(db.String(20), default='active')  # active, suspended, terminated
    user = db.relationship('User', backref='employee', uselist=False)

    def encrypt_sensitive_data(self):
        if self.salary:
            self.salary = Config.FERNET.encrypt(self.salary.encode()).decode()
        if self.nin:
            self.nin = Config.FERNET.encrypt(self.nin.encode()).decode()

    def decrypt_sensitive_data(self):
        if self.salary:
            self.salary = Config.FERNET.decrypt(self.salary.encode()).decode()
        if self.nin:
            self.nin = Config.FERNET.decrypt(self.nin.encode()).decode()

class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    manager_id = db.Column(db.Integer, db.ForeignKey('employee.id'))

class LeaveRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'))
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    leave_type = db.Column(db.String(20), nullable=False)  # annual, sick, maternity, etc.
    reason = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    approved_by = db.Column(db.Integer, db.ForeignKey('employee.id'))
    approval_date = db.Column(db.DateTime)

class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'))
    document_type = db.Column(db.String(50), nullable=False)  # contract, id, certificate, etc.
    file_path = db.Column(db.String(255), nullable=False)
    expiry_date = db.Column(db.Date)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

class DisciplinaryRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'))
    incident_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=False)
    action_taken = db.Column(db.String(100), nullable=False)  # warning, suspension, termination
    severity = db.Column(db.String(20), nullable=False)  # low, medium, high
    issued_by = db.Column(db.Integer, db.ForeignKey('employee.id'))
    issued_date = db.Column(db.DateTime, default=datetime.utcnow)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'))
    date = db.Column(db.Date, nullable=False)
    check_in = db.Column(db.Time)
    check_out = db.Column(db.Time)
    hours_worked = db.Column(db.Float)
    status = db.Column(db.String(20), default='present')  # present, absent, late, leave

class Payroll(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employee_id = db.Column(db.Integer, db.ForeignKey('employee.id'))
    pay_period = db.Column(db.String(20), nullable=False)  # e.g., "2023-10"
    base_salary = db.Column(db.String(255))  # Encrypted
    bonuses = db.Column(db.String(255))  # Encrypted
    deductions = db.Column(db.String(255))  # Encrypted
    net_pay = db.Column(db.String(255))  # Encrypted
    payment_date = db.Column(db.Date)
    status = db.Column(db.String(20), default='draft')  # draft, approved, paid

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('employee.id'))
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class AuditLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    action = db.Column(db.String(100), nullable=False)
    target_type = db.Column(db.String(50))  # employee, leave, document, etc.
    target_id = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(45))
    details = db.Column(db.Text)

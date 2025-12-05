from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify
from models import db, Employee, User, Department, AuditLog
from app import send_notification

employees_bp = Blueprint('employees', __name__)

@employees_bp.route('/')
def list_employees():
    if 'user_id' not in session:
        return redirect(url_for('index'))
    
    user = User.query.get(session['user_id'])
    
    if user.role == 'admin':
        employees = Employee.query.all()
    elif user.role == 'hr':
        employees = Employee.query.filter(Employee.status != 'terminated').all()
    else:
        # Employees can only see their own profile
        employees = [Employee.query.get(user.employee_id)]
    
    return render_template('employees.html', employees=employees)

@employees_bp.route('/add', methods=['GET', 'POST'])
def add_employee():
    if 'user_id' not in session or session['role'] not in ['admin', 'hr']:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        # Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form['phone']
        department_id = request.form['department_id']
        position = request.form['position']
        hire_date = request.form['hire_date']
        salary = request.form['salary']
        nin = request.form['nin']
        
        # Create employee
        employee = Employee(
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            department_id=department_id,
            position=position,
            hire_date=hire_date,
            salary=salary,
            nin=nin
        )
        
        # Encrypt sensitive data
        employee.encrypt_sensitive_data()
        
        db.session.add(employee)
        db.session.commit()
        
        # Create user account
        username = f"{first_name.lower()}.{last_name.lower()}"
        password = "tempPassword123"  # In production, generate a secure temporary password
        
        user = User(
            username=username,
            role='employee',
            employee_id=employee.id
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Log action
        audit = AuditLog(
            user_id=session['user_id'],
            action='create_employee',
            target_type='employee',
            target_id=employee.id,
            details=f"Created employee: {employee.first_name} {employee.last_name}"
        )
        db.session.add(audit)
        db.session.commit()
        
        # Send notification to HR
        send_notification(
            user_id=session['user_id'],
            message=f"New employee added: {employee.first_name} {employee.last_name}"
        )
        
        flash('Employee added successfully!', 'success')
        return redirect(url_for('employees.list_employees'))
    
    departments = Department.query.all()
    return render_template('add_employee.html', departments=departments)

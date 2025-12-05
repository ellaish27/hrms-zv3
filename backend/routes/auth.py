from flask import Blueprint, request, render_template, redirect, url_for, session, flash, jsonify
from datetime import datetime, timedelta
from models import db, User, Employee, AuditLog
from config import Config

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            flash('Invalid username or password', 'danger')
            return redirect(url_for('index'))
        
        # Check if account is locked
        if user.locked_until and user.locked_until > datetime.utcnow():
            flash('Account locked. Try again later.', 'danger')
            return redirect(url_for('index'))
        
        if user.check_password(password):
            # Reset failed attempts on successful login
            user.failed_attempts = 0
            user.locked_until = None
            db.session.commit()
            
            session['user_id'] = user.id
            session['role'] = user.role
            
            # Log successful login
            audit = AuditLog(
                user_id=user.id,
                action='login',
                ip_address=request.remote_addr
            )
            db.session.add(audit)
            db.session.commit()
            
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            elif user.role == 'hr':
                return redirect(url_for('hr_dashboard'))
            else:
                return redirect(url_for('employee_dashboard'))
        else:
            # Increment failed attempts
            user.failed_attempts += 1
            
            # Lock account if too many attempts
            if user.failed_attempts >= Config.LOGIN_ATTEMPTS_LIMIT:
                user.locked_until = datetime.utcnow() + timedelta(seconds=Config.LOCKOUT_TIME)
                flash('Account locked due to too many failed attempts. Try again later.', 'danger')
            else:
                remaining_attempts = Config.LOGIN_ATTEMPTS_LIMIT - user.failed_attempts
                flash(f'Invalid password. {remaining_attempts} attempts remaining.', 'danger')
            
            db.session.commit()
            
            # Log failed attempt
            audit = AuditLog(
                user_id=user.id,
                action='failed_login',
                ip_address=request.remote_addr,
                details=f"Attempt {user.failed_attempts}"
            )
            db.session.add(audit)
            db.session.commit()
            
            return redirect(url_for('index'))
    
    return redirect(url_for('index'))

@auth_bp.route('/logout')
def logout():
    if 'user_id' in session:
        # Log logout
        audit = AuditLog(
            user_id=session['user_id'],
            action='logout',
            ip_address=request.remote_addr
        )
        db.session.add(audit)
        db.session.commit()
        
        session.clear()
    return redirect(url_for('index'))

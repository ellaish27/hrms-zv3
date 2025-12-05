from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os
from config import Config
from models import db, User, Employee, Notification, AuditLog
from routes.auth import auth_bp
from routes.employees import employees_bp
from routes.leave import leave_bp
from routes.documents import documents_bp
from routes.discipline import discipline_bp
from routes.analytics import analytics_bp
from routes.notifications import notifications_bp

app = Flask(__name__, template_folder='../frontend')
app.config.from_object(Config)
db.init_app(app)

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(employees_bp, url_prefix='/employees')
app.register_blueprint(leave_bp, url_prefix='/leave')
app.register_blueprint(documents_bp, url_prefix='/documents')
app.register_blueprint(discipline_bp, url_prefix='/discipline')
app.register_blueprint(analytics_bp, url_prefix='/analytics')
app.register_blueprint(notifications_bp, url_prefix='/notifications')

@app.route('/')
def index():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif user.role == 'hr':
            return redirect(url_for('hr_dashboard'))
        else:
            return redirect(url_for('employee_dashboard'))
    return render_template('index.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'admin':
        return redirect(url_for('index'))
    return render_template('dashboard_admin.html')

@app.route('/hr_dashboard')
def hr_dashboard():
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'hr':
        return redirect(url_for('index'))
    return render_template('dashboard_hr.html')

@app.route('/employee_dashboard')
def employee_dashboard():
    if 'user_id' not in session or User.query.get(session['user_id']).role != 'employee':
        return redirect(url_for('index'))
    return render_template('dashboard_employee.html')

def send_notification(user_id, message):
    notification = Notification(
        recipient_id=user_id,
        message=message
    )
    db.session.add(notification)
    db.session.commit()

# Initialize the database
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)

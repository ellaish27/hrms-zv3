CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    password_hash VARCHAR(128) NOT NULL,
    role VARCHAR(20) NOT NULL,
    failed_attempts INT DEFAULT 0,
    locked_until TIMESTAMP,
    employee_id INTEGER,
    FOREIGN KEY (employee_id) REFERENCES employee(id)
);

CREATE TABLE employee (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    phone VARCHAR(20),
    department_id INTEGER,
    position VARCHAR(50),
    hire_date DATE NOT NULL,
    salary TEXT,  -- Encrypted
    nin TEXT,  -- Encrypted National Insurance Number
    status VARCHAR(20) DEFAULT 'active',
    FOREIGN KEY (department_id) REFERENCES department(id)
);

CREATE TABLE department (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    manager_id INTEGER,
    FOREIGN KEY (manager_id) REFERENCES employee(id)
);

CREATE TABLE leave_request (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    leave_type VARCHAR(20) NOT NULL,
    reason TEXT,
    status VARCHAR(20) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    approved_by INTEGER,
    approval_date TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employee(id),
    FOREIGN KEY (approved_by) REFERENCES employee(id)
);

CREATE TABLE document (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    document_type VARCHAR(50) NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    expiry_date DATE,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employee(id)
);

CREATE TABLE disciplinary_record (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    incident_date DATE NOT NULL,
    description TEXT NOT NULL,
    action_taken VARCHAR(100) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    issued_by INTEGER NOT NULL,
    issued_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employee(id),
    FOREIGN KEY (issued_by) REFERENCES employee(id)
);

CREATE TABLE attendance (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    date DATE NOT NULL,
    check_in TIME,
    check_out TIME,
    hours_worked FLOAT,
    status VARCHAR(20) DEFAULT 'present',
    FOREIGN KEY (employee_id) REFERENCES employee(id)
);

CREATE TABLE payroll (
    id SERIAL PRIMARY KEY,
    employee_id INTEGER NOT NULL,
    pay_period VARCHAR(20) NOT NULL,
    base_salary TEXT,  -- Encrypted
    bonuses TEXT,  -- Encrypted
    deductions TEXT,  -- Encrypted
    net_pay TEXT,  -- Encrypted
    payment_date DATE,
    status VARCHAR(20) DEFAULT 'draft',
    FOREIGN KEY (employee_id) REFERENCES employee(id)
);

CREATE TABLE notification (
    id SERIAL PRIMARY KEY,
    recipient_id INTEGER NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (recipient_id) REFERENCES employee(id)
);

CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    user_id INTEGER,
    action VARCHAR(100) NOT NULL,
    target_type VARCHAR(50),
    target_id INTEGER,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address VARCHAR(45),
    details TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Create indexes for performance
CREATE INDEX idx_employee_status ON employee(status);
CREATE INDEX idx_leave_status ON leave_request(status);
CREATE INDEX idx_notification_recipient ON notification(recipient_id);
CREATE INDEX idx_audit_user ON audit_log(user_id);
CREATE INDEX idx_audit_timestamp ON audit_log(timestamp);

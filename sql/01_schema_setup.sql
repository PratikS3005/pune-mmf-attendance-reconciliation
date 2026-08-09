-- =============================================================================
-- GE Aerospace Pune MMF - Attendance & Labor Vouchering Schema Setup
-- Database: SQLite / PostgreSQL Compatible
-- Unified Key: (emp_sso, shift_date)
-- =============================================================================

-- 1. HRMS Active Roster Table
DROP TABLE IF EXISTS hrms_employee_roster;
CREATE TABLE hrms_employee_roster (
    emp_sso VARCHAR(20) PRIMARY KEY,
    employee_name VARCHAR(100) NOT NULL,
    department VARCHAR(50) NOT NULL,          -- e.g., Machining, Assembly, Quality, Maintenance
    shift_code VARCHAR(10) NOT NULL,          -- e.g., S1 (06:00-14:30), S2 (14:30-23:00), S3 (23:00-06:00)
    is_active INTEGER DEFAULT 1
);

-- 2. Kronos Timekeeping Attendance Log
DROP TABLE IF EXISTS kronos_attendance_log;
CREATE TABLE kronos_attendance_log (
    log_id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_sso VARCHAR(20) NOT NULL,
    shift_date DATE NOT NULL,
    clock_in DATETIME NOT NULL,
    clock_out DATETIME,
    badge_hours REAL NOT NULL DEFAULT 0.0,
    FOREIGN KEY (emp_sso) REFERENCES hrms_employee_roster(emp_sso)
);

-- 3. Labor Vouchering Log (Work Order Tracking)
DROP TABLE IF EXISTS labor_vouchering_log;
CREATE TABLE labor_vouchering_log (
    voucher_id INTEGER PRIMARY KEY AUTOINCREMENT,
    emp_sso VARCHAR(20) NOT NULL,
    shift_date DATE NOT NULL,
    work_order_id VARCHAR(30) NOT NULL,
    labor_category VARCHAR(20) NOT NULL,       -- DIRECT, INDIRECT, REWORK, LOST_TIME
    vouched_hours REAL NOT NULL,
    activity_description TEXT,
    FOREIGN KEY (emp_sso) REFERENCES hrms_employee_roster(emp_sso)
);

-- Indexes for high-performance join operations on composite keys
CREATE INDEX IF NOT EXISTS idx_kronos_composite ON kronos_attendance_log (emp_sso, shift_date);
CREATE INDEX IF NOT EXISTS idx_vouchering_composite ON labor_vouchering_log (emp_sso, shift_date);

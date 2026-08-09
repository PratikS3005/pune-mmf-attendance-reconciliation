"""
GE Aerospace Pune MMF - Mock Enterprise Data Generator
Populates SQLite database with multi-source HRMS, Kronos, and Vouchering logs.
"""

import os
import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(__file__), "sample_schema.db")
SQL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "sql")

DEPARTMENTS = ["Machining", "Turbine Assembly", "Quality Inspection", "Maintenance", "Sub-Assembly"]
SHIFTS = ["S1", "S2", "S3"]

EMPLOYEES = [
    ("GE500101", "Aarav Sharma", "Machining", "S1"),
    ("GE500102", "Priya Kulkarni", "Turbine Assembly", "S1"),
    ("GE500103", "Rahul Deshmukh", "Machining", "S2"),
    ("GE500104", "Neha Patil", "Quality Inspection", "S1"),
    ("GE500105", "Amit Joshi", "Maintenance", "S3"),
    ("GE500106", "Siddharth Verma", "Sub-Assembly", "S2"),
    ("GE500107", "Ananya Rao", "Turbine Assembly", "S1"),
    ("GE500108", "Vikram Mane", "Machining", "S2"),
    ("GE500109", "Pooja Shinde", "Quality Inspection", "S3"),
    ("GE500110", "Rohan Pawar", "Maintenance", "S1"),
    ("GE500111", "Sneha Kadam", "Sub-Assembly", "S2"),
    ("GE500112", "Tanmay Gaikwad", "Machining", "S1"),
]

def generate_database():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Run Schema Setup
    with open(os.path.join(SQL_DIR, "01_schema_setup.sql"), "r") as f:
        cursor.executescript(f.read())

    # 2. Populate HRMS Active Roster
    for sso, name, dept, shift in EMPLOYEES:
        cursor.execute(
            "INSERT INTO hrms_employee_roster (emp_sso, employee_name, department, shift_code, is_active) VALUES (?, ?, ?, ?, 1)",
            (sso, name, dept, shift)
        )

    # 3. Populate Kronos and Vouchering logs over 14 days
    start_date = datetime.now() - timedelta(days=14)
    
    for day_offset in range(14):
        current_date = (start_date + timedelta(days=day_offset)).strftime("%Y-%m-%d")
        
        for sso, name, dept, shift in EMPLOYEES:
            # Skip weekends randomly
            date_obj = datetime.strptime(current_date, "%Y-%m-%d")
            if date_obj.weekday() in (5, 6):
                continue
            
            # Badge hours typically 8.0 to 8.5 hours
            badge_hours = round(random.choice([8.0, 8.25, 8.5]), 2)
            clock_in = f"{current_date} 06:00:00"
            clock_out = f"{current_date} 14:30:00"
            
            cursor.execute(
                "INSERT INTO kronos_attendance_log (emp_sso, shift_date, clock_in, clock_out, badge_hours) VALUES (?, ?, ?, ?, ?)",
                (sso, current_date, clock_in, clock_out, badge_hours)
            )

            # Scenario Generation
            # 10% chance of unvouched attendance
            scenario = random.choices(
                ["COMPLIANT", "UNVOUCHED", "UNDER_VOUCHED", "HIGH_INDIRECT", "REWORK"],
                weights=[0.60, 0.08, 0.12, 0.10, 0.10]
            )[0]
            
            if scenario == "UNVOUCHED":
                continue # No vouchering entries logged
            elif scenario == "COMPLIANT":
                direct = round(badge_hours * 0.80, 2)
                indirect = round(badge_hours * 0.15, 2)
                lost = round(badge_hours - (direct + indirect), 2)
                
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, f"WO-GE-{random.randint(1000, 9999)}", "DIRECT", direct, "CNC Turbine Blade Machining"))
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, f"WO-GE-{random.randint(1000, 9999)}", "INDIRECT", indirect, "Tooling Setup & Daily Shift Handover"))
                if lost > 0:
                    cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                                   (sso, current_date, "WO-MISC-LOST", "LOST_TIME", lost, "Scheduled Maintenance Wait"))
            elif scenario == "UNDER_VOUCHED":
                direct = round(badge_hours * 0.50, 2)
                indirect = round(badge_hours * 0.15, 2)
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, f"WO-GE-{random.randint(1000, 9999)}", "DIRECT", direct, "Component Inspection"))
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, f"WO-GE-{random.randint(1000, 9999)}", "INDIRECT", indirect, "Safety Briefing"))
            elif scenario == "HIGH_INDIRECT":
                direct = round(badge_hours * 0.40, 2)
                indirect = round(badge_hours * 0.40, 2)
                lost = round(badge_hours * 0.20, 2)
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, f"WO-GE-{random.randint(1000, 9999)}", "DIRECT", direct, "Assembly Line Operation"))
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, f"WO-GE-{random.randint(1000, 9999)}", "INDIRECT", indirect, "Audit Documentation & Inventory"))
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, "WO-MISC-LOST", "LOST_TIME", lost, "Unplanned Machine Breakdown"))
            elif scenario == "REWORK":
                direct = round(badge_hours * 0.50, 2)
                rework = round(badge_hours * 0.35, 2)
                indirect = round(badge_hours - (direct + rework), 2)
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, f"WO-GE-{random.randint(1000, 9999)}", "DIRECT", direct, "Primary Assembly"))
                cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                               (sso, current_date, f"WO-GE-RWK-{random.randint(100, 999)}", "REWORK", rework, "Dimensional Tolerance Corrective Work"))
                if indirect > 0:
                    cursor.execute("INSERT INTO labor_vouchering_log (emp_sso, shift_date, work_order_id, labor_category, vouched_hours, activity_description) VALUES (?, ?, ?, ?, ?, ?)",
                                   (sso, current_date, "WO-MISC-IND", "INDIRECT", indirect, "Cleaning & Calibration"))

    conn.commit()

    # 4. Run Reconciliation Pipeline & Exception View SQL scripts
    with open(os.path.join(SQL_DIR, "02_reconciliation_pipeline.sql"), "r") as f:
        cursor.executescript(f.read())

    # Fix view execution in script
    with open(os.path.join(SQL_DIR, "03_exception_detection.sql"), "r") as f:
        sql_content = f.read()
        # Remove comment label if present
        if "VIEW_EXCEPTIONS:" in sql_content:
            sql_content = sql_content.replace("VIEW_EXCEPTIONS:", "")
        cursor.executescript(sql_content)

    conn.commit()
    conn.close()
    print(f"[SUCCESS] Successfully initialized synthetic enterprise database at {DB_PATH}")

if __name__ == "__main__":
    generate_database()

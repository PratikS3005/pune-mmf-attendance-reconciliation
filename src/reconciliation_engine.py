"""
GE Aerospace Pune MMF - Reconciliation Engine
"""

import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "sample_schema.db")

class ReconciliationEngine:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def get_connection(self):
        if not os.path.exists(self.db_path):
            from data.generate_mock_data import generate_database
            generate_database()
        return sqlite3.connect(self.db_path)

    def fetch_daily_reconciliation(self, start_date=None, end_date=None, department=None):
        conn = self.get_connection()
        query = "SELECT * FROM daily_labor_reconciliation WHERE 1=1"
        params = []

        if start_date:
            query += " AND shift_date >= ?"
            params.append(start_date)
        if end_date:
            query += " AND shift_date <= ?"
            params.append(end_date)
        if department and department != "All":
            query += " AND department = ?"
            params.append(department)

        query += " ORDER BY shift_date DESC, emp_sso ASC"
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        return df

    def fetch_exceptions(self, department=None):
        conn = self.get_connection()
        query = "SELECT * FROM view_operational_exceptions WHERE 1=1"
        params = []

        if department and department != "All":
            query += " AND department = ?"
            params.append(department)

        query += " ORDER BY shift_date DESC"
        df = pd.read_sql_query(query, conn, params=params)
        conn.close()
        return df

    def get_kpi_summary(self, df):
        if df.empty:
            return {
                "total_records": 0,
                "total_badge_hours": 0.0,
                "total_vouched_hours": 0.0,
                "overall_vouchering_pct": 0.0,
                "direct_vouchering_pct": 0.0,
                "untracked_hours": 0.0,
            }

        total_badge = df["badge_hours"].sum()
        total_vouched = df["total_vouched_hours"].sum()
        direct_hours = df["direct_hours"].sum()
        untracked = df["hours_discrepancy"].clip(lower=0).sum()

        overall_vouchering = (total_vouched / total_badge * 100.0) if total_badge > 0 else 0.0
        direct_vouchering = (direct_hours / total_badge * 100.0) if total_badge > 0 else 0.0

        return {
            "total_records": len(df),
            "total_badge_hours": round(total_badge, 2),
            "total_vouched_hours": round(total_vouched, 2),
            "overall_vouchering_pct": round(overall_vouchering, 2),
            "direct_vouchering_pct": round(direct_vouchering, 2),
            "untracked_hours": round(untracked, 2),
        }

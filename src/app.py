"""
GE Aerospace Pune MMF - Attendance & Vouchering Reconciliation Dashboard
Simulates TIBCO Spotfire Operational BI Portal
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

from src.reconciliation_engine import ReconciliationEngine
from src.excel_auditor import generate_excel_audit_report
from data.generate_mock_data import generate_database, DB_PATH

# Page Config
st.set_page_config(
    page_title="GE Aerospace | Pune MMF Vouchering Reconciliation",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling
st.markdown("""
<style>
    .main { background-color: #0e1117; }
    .stMetric {
        background-color: #1e222d;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #0052cc;
    }
    .metric-container {
        display: flex;
        justify-content: space-between;
    }
    .header-banner {
        background: linear-gradient(90deg, #002060 0%, #0052cc 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin-bottom: 25px;
    }
    .header-banner h1 { color: white; margin: 0; font-size: 26px; font-weight: 700; }
    .header-banner p { color: #d0dbe5; margin: 5px 0 0 0; font-size: 14px; }
</style>
""", unsafe_allow_html=True)

# Ensure Database Exists
if not os.path.exists(DB_PATH):
    generate_database()

engine = ReconciliationEngine()

# Header Banner
st.markdown("""
<div class="header-banner">
    <h1>✈️ GE Aerospace — Pune MMF Attendance & Vouchering Reconciliation System</h1>
    <p>Enterprise Multi-Source Workforce Reconciliation Pipeline (Kronos Timekeeping ⟷ HRMS ⟷ Labor Vouchering)</p>
</div>
""", unsafe_allow_html=True)

# Sidebar Filters
st.sidebar.header("🔍 Operational Filters")

# Reload Data Button
if st.sidebar.button("🔄 Regenerate Pipeline Data"):
    generate_database()
    st.sidebar.success("Database regenerated!")
    st.rerun()

# Department Filter
df_all = engine.fetch_daily_reconciliation()
departments = ["All"] + sorted(list(df_all["department"].unique())) if not df_all.empty else ["All"]
selected_dept = st.sidebar.selectbox("Department / Cell", departments)

# Date Filter
if not df_all.empty:
    min_date = datetime.strptime(df_all["shift_date"].min(), "%Y-%m-%d")
    max_date = datetime.strptime(df_all["shift_date"].max(), "%Y-%m-%d")
    date_range = st.sidebar.date_input("Shift Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)
    start_d = date_range[0].strftime("%Y-%m-%d") if len(date_range) > 0 else None
    end_d = date_range[1].strftime("%Y-%m-%d") if len(date_range) > 1 else None
else:
    start_d, end_d = None, None

# Fetch Data
df_filtered = engine.fetch_daily_reconciliation(start_date=start_d, end_date=end_d, department=selected_dept)
df_exceptions = engine.fetch_exceptions(department=selected_dept)
kpis = engine.get_kpi_summary(df_filtered)

# KPI Cards Row
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("Total Shifts Logged", f"{kpis['total_records']}")
with col2:
    st.metric("Total Badge Hours", f"{kpis['total_badge_hours']} hrs")
with col3:
    st.metric("Total Vouched Hours", f"{kpis['total_vouched_hours']} hrs")
with col4:
    st.metric("Total Vouchering %", f"{kpis['overall_vouchering_pct']}%")
with col5:
    st.metric("Direct Efficiency %", f"{kpis['direct_vouchering_pct']}%")

st.markdown("---")

# Main Tabs (Spotfire View Simulation)
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Labor Allocation & Productivity",
    "⚠️ Real-Time Compliance Exceptions",
    "🏢 Departmental Analytics",
    "📥 Data Export & Audit Check"
])

with tab1:
    st.subheader("Workforce Productivity & Hours Breakdown")
    c1, c2 = st.columns(2)
    
    with c1:
        if not df_filtered.empty:
            category_totals = {
                "Direct Labor": df_filtered["direct_hours"].sum(),
                "Indirect Labor": df_filtered["indirect_hours"].sum(),
                "Rework Hours": df_filtered["rework_hours"].sum(),
                "Lost / Idle Hours": df_filtered["lost_hours"].sum()
            }
            fig_pie = px.pie(
                values=list(category_totals.values()),
                names=list(category_totals.keys()),
                title="Total Labor Category Distribution",
                hole=0.4,
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            st.plotly_chart(fig_pie, use_container_width=True)
            
    with c2:
        if not df_filtered.empty:
            daily_trend = df_filtered.groupby("shift_date")[["badge_hours", "total_vouched_hours", "direct_hours"]].sum().reset_index()
            fig_trend = px.line(
                daily_trend,
                x="shift_date",
                y=["badge_hours", "total_vouched_hours", "direct_hours"],
                labels={"value": "Hours", "variable": "Metric", "shift_date": "Date"},
                title="Daily Attendance vs Vouchering Hours Trend",
                markers=True
            )
            st.plotly_chart(fig_trend, use_container_width=True)

with tab2:
    st.subheader("Operational Compliance Flags & Exceptions")
    st.info("Automated exception logic flags unvouched shifts, shift mismatches, and direct vouchering shortfalls in real time.")
    
    if not df_exceptions.empty:
        exc_count = len(df_exceptions)
        st.warning(f"⚠️ Flagged {exc_count} Compliance Exception(s) requiring supervisor review.")
        
        st.dataframe(
            df_exceptions[["emp_sso", "employee_name", "department", "shift_date", "badge_hours", "total_vouched_hours", "exception_status", "recommendation"]],
            use_container_width=True
        )
    else:
        st.success("✅ All active shifts are fully compliant with labor vouchering targets!")

with tab3:
    st.subheader("Departmental Performance Comparison")
    if not df_filtered.empty:
        dept_grp = df_filtered.groupby("department")[["badge_hours", "total_vouched_hours", "direct_hours"]].sum().reset_index()
        dept_grp["Vouchering_Pct"] = (dept_grp["total_vouched_hours"] / dept_grp["badge_hours"] * 100.0).round(2)
        dept_grp["Direct_Pct"] = (dept_grp["direct_hours"] / dept_grp["badge_hours"] * 100.0).round(2)
        
        fig_bar = px.bar(
            dept_grp,
            x="department",
            y=["Vouchering_Pct", "Direct_Pct"],
            barmode="group",
            title="Departmental Total Vouchering % vs Direct Vouchering %",
            labels={"value": "Percentage (%)", "variable": "Metric"}
        )
        st.plotly_chart(fig_bar, use_container_width=True)

with tab4:
    st.subheader("Raw Data & Automated Audit Export")
    st.markdown("Download management-ready Excel reports containing reconciled daily logs, exception lists, and audit checks.")
    
    col_d1, col_d2 = st.columns([3, 1])
    with col_d1:
        st.dataframe(df_filtered, height=350, use_container_width=True)
    with col_d2:
        st.markdown("#### Audit Export Options")
        excel_bytes = generate_excel_audit_report(df_filtered, df_exceptions, kpis)
        st.download_button(
            label="📥 Download Excel Audit Report (.xlsx)",
            data=excel_bytes,
            file_name=f"GE_MMF_Reconciliation_Audit_{datetime.now().strftime('%Y%m%d')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

st.markdown("---")
st.caption("Developed by Pratik Sawant | Data Analytics Engineering Portfolio | GE Aerospace Pune MMF Context")

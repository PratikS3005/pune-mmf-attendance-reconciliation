# Pune MMF Attendance & Vouchering Reconciliation System ✈️

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![SQL](https://img.shields.io/badge/SQL-Relational%20Pipeline-orange.svg)]()
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red.svg)](https://streamlit.io/)
[![Enterprise Context](https://img.shields.io/badge/Context-GE%20Aerospace%20Pune%20MMF-002060.svg)]()

An enterprise-grade workforce data reconciliation and operational compliance analytics engine developed for multi-source labor management at **GE Aerospace (Pune Multi-modal Manufacturing Facility - MMF)**.

This system unifies fragmented workforce data across **HRMS Active Roster**, **Kronos Badge Timekeeping**, and **Manufacturing Labor Vouchering (ERP/MES Work Orders)** to track labor utilization, flag compliance exceptions, and audit operational metrics in real-time.

---

## 🌟 Key Architecture & Capabilities

```mermaid
flowchart TD
    HRMS[HRMS Active Roster DB\nemp_sso, dept, shift] --> ETL[SQL Daily Reconciliation Layer\nKey: emp_sso + shift_date]
    KRONOS[Kronos Timekeeping DB\nclock_in, clock_out, badge_hours] --> ETL
    VOUCHER[Labor Vouchering ERP DB\nwork_order, labor_category, hours] --> ETL
    
    ETL --> KPI[Reconciled Data Table\ndaily_labor_reconciliation]
    ETL --> EXC[Exception Detection Engine\nview_operational_exceptions]
    
    KPI --> DASH[TIBCO Spotfire Sim Dashboard\nStreamlit + Plotly]
    EXC --> DASH
    KPI --> EXCEL[Automated MS Excel Audit Exporter\nopenpyxl multi-tab report]
```

### 1. Unified Daily Reconciliation Layer (`emp_sso + shift_date`)
- Consolidates employee badge time (`badge_hours`) against work order vouchering (`vouched_hours`).
- Categorizes labor hours into **Direct**, **Indirect**, **Rework**, and **Lost / Idle Time**.
- Automatically computes operational metrics:
  - **Total Vouchering %** = $(\text{Total Vouched Hours} / \text{Badge Hours}) \times 100$
  - **Direct Vouchering %** = $(\text{Direct Labor Hours} / \text{Badge Hours}) \times 100$
  - **Hours Discrepancy** = $\text{Badge Hours} - \text{Total Vouched Hours}$

### 2. Automated Operational Exception Engine
- Flags real-time compliance flags:
  - `CRITICAL: UNVOUCHED_ATTENDANCE` — Clocked in via Kronos badge but 0 hours logged in vouchering system.
  - `WARNING: UNDER_VOUCHED` — Unexplained untracked labor hours ($< 85\%$ total vouchering).
  - `ALERT: LOW_DIRECT_EFFICIENCY` — Direct manufacturing labor ratio below target threshold ($< 65\%$).
  - `ALERT: HIGH_LOST_TIME` — Unallocated machine breakdown or delay hours logged.

### 3. TIBCO Spotfire BI Simulation Portal (Streamlit + Plotly)
- Interactive executive dashboard featuring KPI cards, labor distribution pie charts, daily attendance vs. vouchering trendlines, and departmental performance comparisons.

### 4. Excel Audit & Reconciliation Exporter
- Generates multi-tab formatted Excel audit reports with executive summary blocks, conditional formatting, and exception lists for management reviews.

---

## 📁 Repository Structure

```
pune-mmf-attendance-reconciliation/
├── sql/
│   ├── 01_schema_setup.sql          # DDL schema for HRMS, Kronos & Vouchering tables
│   ├── 02_reconciliation_pipeline.sql # SQL ETL pipeline for composite key (emp_sso, shift_date)
│   └── 03_exception_detection.sql   # Real-time compliance flag SQL views
├── data/
│   └── generate_mock_data.py        # Synthetic enterprise data generator
├── src/
│   ├── reconciliation_engine.py    # Python SQLite ETL execution engine
│   ├── excel_auditor.py             # Formatted Excel audit workbook generator
│   └── app.py                       # Interactive Streamlit BI web dashboard
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚡ Quickstart Guide

### 1. Prerequisites & Installation
Ensure Python 3.9+ is installed. Clone the repository and install required packages:

```bash
git clone https://github.com/PratikS3005/pune-mmf-attendance-reconciliation.git
cd pune-mmf-attendance-reconciliation
pip install -r requirements.txt
```

### 2. Generate Synthetic Database
Run the mock data script to create and populate the SQLite enterprise database:

```bash
python data/generate_mock_data.py
```

### 3. Launch Interactive BI Dashboard
Start the Streamlit web application:

```bash
streamlit run src/app.py
```
Open your browser at `http://localhost:8501` to explore the dashboard and export Excel audit reports.

---

## 📄 License & Attribution
Developed by **Pratik Sawant** as part of technical data engineering portfolio demonstrating enterprise pipeline architecture and operational workforce analytics.

-- =============================================================================
-- GE Aerospace Pune MMF - Consolidated Daily Reconciliation Pipeline
-- Composite Grain: (emp_sso, shift_date)
-- Calculates: Badge Hours, Direct, Indirect, Rework, Lost Hours,
--             Total Vouchering %, Direct Vouchering %, Hours Discrepancy
-- =============================================================================

DROP TABLE IF EXISTS daily_labor_reconciliation;

CREATE TABLE daily_labor_reconciliation AS
WITH aggregated_vouchering AS (
    SELECT 
        emp_sso,
        shift_date,
        SUM(CASE WHEN UPPER(labor_category) = 'DIRECT' THEN vouched_hours ELSE 0 END) AS direct_hours,
        SUM(CASE WHEN UPPER(labor_category) = 'INDIRECT' THEN vouched_hours ELSE 0 END) AS indirect_hours,
        SUM(CASE WHEN UPPER(labor_category) = 'REWORK' THEN vouched_hours ELSE 0 END) AS rework_hours,
        SUM(CASE WHEN UPPER(labor_category) = 'LOST_TIME' THEN vouched_hours ELSE 0 END) AS lost_hours,
        SUM(vouched_hours) AS total_vouched_hours
    FROM labor_vouchering_log
    GROUP BY emp_sso, shift_date
),
reconciled_base AS (
    SELECT 
        h.emp_sso,
        h.employee_name,
        h.department,
        h.shift_code,
        k.shift_date,
        COALESCE(k.badge_hours, 0.0) AS badge_hours,
        COALESCE(v.direct_hours, 0.0) AS direct_hours,
        COALESCE(v.indirect_hours, 0.0) AS indirect_hours,
        COALESCE(v.rework_hours, 0.0) AS rework_hours,
        COALESCE(v.lost_hours, 0.0) AS lost_hours,
        COALESCE(v.total_vouched_hours, 0.0) AS total_vouched_hours,
        (COALESCE(k.badge_hours, 0.0) - COALESCE(v.total_vouched_hours, 0.0)) AS hours_discrepancy
    FROM kronos_attendance_log k
    INNER JOIN hrms_employee_roster h ON k.emp_sso = h.emp_sso
    LEFT JOIN aggregated_vouchering v ON k.emp_sso = v.emp_sso AND k.shift_date = v.shift_date
)
SELECT 
    emp_sso,
    employee_name,
    department,
    shift_code,
    shift_date,
    badge_hours,
    direct_hours,
    indirect_hours,
    rework_hours,
    lost_hours,
    total_vouched_hours,
    hours_discrepancy,
    -- Total Vouchering % = (Total Vouched Hours / Badge Hours) * 100
    CASE 
        WHEN badge_hours > 0 THEN ROUND((total_vouched_hours / badge_hours) * 100.0, 2)
        ELSE 0.0 
    END AS total_vouchering_pct,
    -- Direct Vouchering % = (Direct Hours / Badge Hours) * 100
    CASE 
        WHEN badge_hours > 0 THEN ROUND((direct_hours / badge_hours) * 100.0, 2)
        ELSE 0.0 
    END AS direct_vouchering_pct
FROM reconciled_base;

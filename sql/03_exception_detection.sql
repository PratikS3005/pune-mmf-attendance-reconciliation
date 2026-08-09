-- =============================================================================
-- GE Aerospace Pune MMF - Automated Exception Detection Logic
-- Flags: UNVOUCHED_ATTENDANCE, SHIFT_MISMATCH, LOW_DIRECT_VOUCHERING,
--        UNEXPLAINED_LOST_TIME, OVER_VOUCHING
-- =============================================================================

VIEW_EXCEPTIONS:
DROP VIEW IF EXISTS view_operational_exceptions;

CREATE VIEW view_operational_exceptions AS
SELECT 
    emp_sso,
    employee_name,
    department,
    shift_code,
    shift_date,
    badge_hours,
    total_vouched_hours,
    direct_vouchering_pct,
    total_vouchering_pct,
    hours_discrepancy,
    CASE 
        WHEN badge_hours > 0 AND total_vouched_hours = 0 THEN 'CRITICAL: UNVOUCHED_ATTENDANCE'
        WHEN total_vouchering_pct < 85.0 THEN 'WARNING: UNDER_VOUCHED'
        WHEN total_vouchering_pct > 105.0 THEN 'WARNING: OVER_VOUCHED'
        WHEN direct_vouchering_pct < 65.0 THEN 'ALERT: LOW_DIRECT_EFFICIENCY'
        WHEN lost_hours > 1.5 THEN 'ALERT: HIGH_LOST_TIME'
        ELSE 'COMPLIANT'
    END AS exception_status,
    CASE
        WHEN badge_hours > 0 AND total_vouched_hours = 0 THEN 'Badge clocked in but 0 work order hours logged in vouchering system.'
        WHEN total_vouchering_pct < 85.0 THEN printf('Untracked labor of %.2f hours detected.', hours_discrepancy)
        WHEN total_vouchering_pct > 105.0 THEN printf('Vouched hours exceed badge time by %.2f hours.', ABS(hours_discrepancy))
        WHEN direct_vouchering_pct < 65.0 THEN 'Direct manufacturing labor ratio below target threshold of 65%.'
        WHEN lost_hours > 1.5 THEN printf('Excessive unallocated lost time logged (%.2f hrs).', lost_hours)
        ELSE 'Workforce vouchering parameters within compliance bounds.'
    END AS recommendation
FROM daily_labor_reconciliation
WHERE 
    (badge_hours > 0 AND total_vouched_hours = 0)
    OR total_vouchering_pct < 85.0
    OR total_vouchering_pct > 105.0
    OR direct_vouchering_pct < 65.0
    OR lost_hours > 1.5;

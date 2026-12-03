-- Run against data/portfolio.db after python model.py
SELECT site, ROUND(SUM(facility_kwh)/SUM(it_kwh),3) AS weighted_pue,
       ROUND(SUM(energy_cost),2) AS energy_cost,
       ROUND(AVG(supplier_otd)*100,2) AS supplier_otd_pct
FROM telemetry GROUP BY site ORDER BY energy_cost DESC;

SELECT site, month, forecast_mw, capacity_mw,
       ROUND(100*forecast_mw/capacity_mw,2) AS forecast_utilization_pct
FROM forecast WHERE forecast_mw/capacity_mw > 0.9 ORDER BY month;

SELECT site, COUNT(*) AS flagged_months FROM telemetry
WHERE risk_flags>0 GROUP BY site ORDER BY flagged_months DESC;

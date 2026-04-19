{{ config(
    materialized='table'
) }}
SELECT
    CAST(NULL AS DATE)          AS ds,
    CAST(NULL AS NUMERIC(10,2)) AS yhat,
    CAST(NULL AS NUMERIC(10,2)) AS yhat_lower,
    CAST(NULL AS NUMERIC(10,2)) AS yhat_upper,
    CAST(NULL AS DATE)          AS run_date
WHERE 1 = 0
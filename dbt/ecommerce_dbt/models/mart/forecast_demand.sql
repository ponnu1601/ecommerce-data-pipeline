{{ config(
    materialized='table'
) }}
SELECT
    CAST(NULL AS INTEGER)       AS product_id,
    CAST(NULL AS DATE)          AS ds,
    CAST(NULL AS NUMERIC(10,2)) AS yhat,
    CAST(NULL AS NUMERIC(10,2)) AS yhat_lower,
    CAST(NULL AS NUMERIC(10,2)) AS yhat_upper
WHERE 1 = 0
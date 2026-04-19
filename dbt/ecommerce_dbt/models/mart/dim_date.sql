WITH date_spine AS (
    SELECT
        DATEADD(DAY, SEQ4(), '2024-01-01') AS date_day
    FROM TABLE(GENERATOR(ROWCOUNT => 365 * 3))
)
SELECT
    date_day                                    AS date_id,
    date_day                                    AS full_date,
    DAYOFWEEK(date_day)                         AS day_of_week,
    DAYNAME(date_day)                           AS day_name,
    DAY(date_day)                               AS day_of_month,
    WEEKOFYEAR(date_day)                        AS week_of_year,
    MONTH(date_day)                             AS month_number,
    MONTHNAME(date_day)                         AS month_name,
    QUARTER(date_day)                           AS quarter,
    YEAR(date_day)                              AS year,
    CASE WHEN DAYOFWEEK(date_day) IN (0, 6)
         THEN TRUE ELSE FALSE END               AS is_weekend
FROM date_spine
ORDER BY date_day
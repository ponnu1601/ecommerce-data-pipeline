WITH orders AS (
    SELECT * FROM {{ ref('stg_orders') }}
),
products AS (
    SELECT * FROM {{ ref('stg_products') }}
),
customers AS (
    SELECT * FROM {{ ref('stg_users') }}
),
dates AS (
    SELECT * FROM {{ ref('dim_date') }}
),
joined AS (
    SELECT
        o.order_id,
        o.user_id,
        o.product_id,
        o.quantity,
        o.unit_price,
        o.discount,
        o.revenue,
        o.status,
        o.created_at,
        DATE(o.created_at)                  AS order_date,

        p.product_name,
        p.category,

        c.full_name                         AS customer_name,
        c.email                             AS customer_email,
        c.city                              AS customer_city,

        d.day_name,
        d.week_of_year,
        d.month_number,
        d.month_name,
        d.quarter,
        d.year,
        d.is_weekend
    FROM orders o
    LEFT JOIN products  p ON o.product_id = p.product_id
    LEFT JOIN customers c ON o.user_id    = c.user_id
    LEFT JOIN dates     d ON DATE(o.created_at) = d.date_id
)
SELECT * FROM joined
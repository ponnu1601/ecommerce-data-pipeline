WITH source AS (

    SELECT * FROM {{ source('raw', 'RAW_ORDERS') }}
),
cleaned AS (
    SELECT
        TRIM(ORDER_ID)                             AS order_id,
        CAST(USER_ID      AS INTEGER)              AS user_id,
        CAST(PRODUCT_ID   AS INTEGER)              AS product_id,
        CAST(QUANTITY     AS INTEGER)              AS quantity,
        CAST(UNIT_PRICE   AS NUMERIC(10, 2))       AS unit_price,
        CAST(DISCOUNT     AS NUMERIC(5, 2))        AS discount,
        ROUND(
            UNIT_PRICE * QUANTITY * (1 - DISCOUNT), 2
        )                                          AS revenue,
        TRIM(LOWER(STATUS))                        AS status,
        CAST(CREATED_AT   AS TIMESTAMP_NTZ)        AS created_at,
        CAST(LOADED_AT    AS TIMESTAMP_NTZ)        AS loaded_at
    FROM source
    WHERE ORDER_ID   IS NOT NULL
      AND USER_ID    IS NOT NULL
      AND PRODUCT_ID IS NOT NULL
      AND QUANTITY   IS NOT NULL
      AND QUANTITY   > 0
)
SELECT * FROM cleaned
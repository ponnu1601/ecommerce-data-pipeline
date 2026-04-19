WITH source AS (
    SELECT * FROM {{ source('raw', 'RAW_PRODUCTS') }}
),
cleaned AS (
    SELECT
        CAST(PRODUCT_ID   AS INTEGER)        AS product_id,
        TRIM(TITLE)                          AS product_name,
        TRIM(LOWER(CATEGORY))                AS category,
        CAST(PRICE        AS NUMERIC(10, 2)) AS price,
        TRIM(DESCRIPTION)                    AS description,
        IMAGE_URL                            AS image_url,
        CAST(LOADED_AT    AS TIMESTAMP_NTZ)  AS loaded_at
    FROM source
    WHERE PRODUCT_ID IS NOT NULL
      AND PRICE      IS NOT NULL
      AND PRICE      > 0
)
SELECT * FROM cleaned
WITH source AS (
    SELECT * FROM {{ ref('stg_products') }}
)
SELECT
    product_id,
    product_name,
    category,
    price,
    description,
    image_url,
    loaded_at
FROM source
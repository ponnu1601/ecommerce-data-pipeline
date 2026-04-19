{{ config(
    materialized='table',
    unique_key='user_id'
) }}
WITH source AS (
    SELECT * FROM {{ ref('stg_users') }}
)
SELECT
    user_id,
    email,
    username,
    first_name,
    last_name,
    full_name,
    phone,
    city,
    street,
    zipcode,
    loaded_at
FROM source
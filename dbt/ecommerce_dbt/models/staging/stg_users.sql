WITH source AS (
    SELECT * FROM {{ source('raw', 'RAW_USERS') }}
),
cleaned AS (
    SELECT
        CAST(USER_ID    AS INTEGER)               AS user_id,
        COALESCE(TRIM(EMAIL), 'unknown@email.com') AS email,
        TRIM(USERNAME)                             AS username,
        TRIM(FIRST_NAME)                           AS first_name,
        TRIM(LAST_NAME)                            AS last_name,
        TRIM(FIRST_NAME)
            || ' ' ||
        TRIM(LAST_NAME)                            AS full_name,
        TRIM(PHONE)                                AS phone,
        TRIM(CITY)                                 AS city,
        TRIM(STREET)                               AS street,
        TRIM(ZIPCODE)                              AS zipcode,
        CAST(LOADED_AT  AS TIMESTAMP_NTZ)          AS loaded_at
    FROM source
    WHERE USER_ID IS NOT NULL
)
SELECT * FROM cleaned
{{
  config(
    materialized='view'
  )
}}

with source_data as (
    select
        id as user_id,
        email,
        full_name,
        country,
        created_at
    from read_parquet('/Users/sahithichandrakanchi/Projects/mini-modern-data-stack/data/staging/users.parquet')
)

select
    user_id,
    email,
    full_name,
    upper(trim(country)) as country,
    created_at,
    try_cast(created_at as date) as signup_date
from source_data
where user_id is not null
  and email is not null


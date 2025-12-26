{{
  config(
    materialized='table'
  )
}}

with staging_users as (
    select * from {{ ref('stg_users') }}
)

select
    user_id,
    email,
    full_name,
    country,
    signup_date,
    created_at,
    -- Data quality: validate email format (basic check)
    case
        when email like '%@%.%' then true
        else false
    end as has_valid_email
from staging_users
where email is not null
  and email != ''
  and email != 'invalid-email'





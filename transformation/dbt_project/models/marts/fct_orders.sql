{{
  config(
    materialized='table'
  )
}}

with staging_orders as (
    select * from {{ ref('stg_orders') }}
),

staging_users as (
    select * from {{ ref('stg_users') }}
),

orders_with_users as (
    select
        o.order_id,
        o.user_id,
        o.amount,
        o.currency,
        o.status,
        o.ordered_at,
        u.country as user_country,
        u.signup_date as user_signup_date,
        -- Surrogate key: order_id (can be enhanced with hash)
        o.order_id as order_key
    from staging_orders o
    left join staging_users u
        on o.user_id = u.user_id
    where o.status in ('created', 'paid', 'shipped', 'cancelled', 'refunded')
      and o.amount is not null
      and o.amount > 0
)

select
    order_key,
    order_id,
    user_id,
    amount,
    currency,
    status,
    ordered_at,
    user_country,
    user_signup_date,
    try_cast(ordered_at as date) as order_date
from orders_with_users





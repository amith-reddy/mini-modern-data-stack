{{
  config(
    materialized='view'
  )
}}

with source_data as (
    select
        order_id,
        user_id,
        amount,
        currency,
        status,
        ordered_at
    from read_parquet('/Users/sahithichandrakanchi/Projects/mini-modern-data-stack/data/staging/orders.parquet')
)

select
    order_id,
    user_id,
    cast(amount as double) as amount,
    currency,
    lower(trim(status)) as status,
    ordered_at
from source_data
where order_id is not null
  and status is not null
  and amount is not null
  and lower(trim(status)) in ('created', 'paid', 'shipped', 'cancelled', 'refunded')


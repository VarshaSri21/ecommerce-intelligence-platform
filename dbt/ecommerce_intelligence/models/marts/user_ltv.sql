select
  user_id,
  lifetime_value
from {{ source('analytics', 'daily_user_ltv') }}

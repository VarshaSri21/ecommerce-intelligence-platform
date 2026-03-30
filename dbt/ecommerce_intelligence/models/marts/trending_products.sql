select
  product_id,
  window_start,
  window_end,
  purchase_events,
  gross_revenue
from {{ source('analytics', 'trending_products_5m') }}

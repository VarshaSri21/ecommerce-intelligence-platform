-- Sample queries for demo screenshots or walkthroughs.

-- 1. Top customers by lifetime value.
select
    user_id,
    lifetime_value
from analytics.daily_user_ltv
order by lifetime_value desc
limit 10;

-- 2. Metadata distribution by acquisition channel.
select
    acquisition_channel,
    count(*) as users
from analytics.user_metadata
group by acquisition_channel
order by users desc;

-- 3. Product metadata coverage by brand.
select
    coalesce(brand, 'unknown') as brand,
    count(*) as products
from analytics.product_metadata
group by coalesce(brand, 'unknown')
order by products desc
limit 10;

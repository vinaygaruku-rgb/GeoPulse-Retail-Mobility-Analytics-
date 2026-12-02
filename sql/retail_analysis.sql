-- GeoPulse: Retail Mobility Analytics
-- SQL Business Analysis Queries

-- 1. Total Footfall by Location
SELECT
    location_name,
    area,
    SUM(footfall) AS total_footfall
FROM retail_data
GROUP BY location_name, area
ORDER BY total_footfall DESC;


-- 2. Peak Shopping Hours
SELECT
    time,
    SUM(footfall) AS total_footfall
FROM retail_data
GROUP BY time
ORDER BY total_footfall DESC;


-- 3. Revenue by Store Category
SELECT
    store_category,
    SUM(revenue) AS total_revenue,
    SUM(transactions) AS total_transactions,
    SUM(footfall) AS total_footfall
FROM retail_data
GROUP BY store_category
ORDER BY total_revenue DESC;


-- 4. Weekday vs Weekend Footfall
SELECT
    day_type,
    AVG(daily_footfall) AS average_daily_footfall
FROM (
    SELECT
        date,
        day_type,
        SUM(footfall) AS daily_footfall
    FROM retail_data
    GROUP BY date, day_type
)
GROUP BY day_type;


-- 5. Conversion Rate by Location
SELECT
    location_name,
    SUM(footfall) AS total_footfall,
    SUM(transactions) AS total_transactions,
    ROUND(
        100.0 * SUM(transactions) / NULLIF(SUM(footfall), 0),
        2
    ) AS conversion_rate
FROM retail_data
GROUP BY location_name
ORDER BY conversion_rate DESC;

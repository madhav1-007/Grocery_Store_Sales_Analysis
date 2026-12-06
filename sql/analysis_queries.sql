
-- QUERY: 01_Total_Revenue_and_Sales

SELECT
    ROUND(SUM(revenue), 2) AS total_revenue,
    SUM(units_sold) AS total_units_sold,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT sku) AS unique_products
FROM sales;


-- QUERY: 02_Category_Wise_Revenue

SELECT
    category,
    ROUND(SUM(revenue), 2) AS total_revenue,
    SUM(units_sold) AS total_units_sold
FROM sales
GROUP BY category
ORDER BY total_revenue DESC;


-- QUERY: 03_Top_10_Best_Selling_Products

SELECT
    sku,
    brand,
    category,
    SUM(units_sold) AS total_units_sold,
    ROUND(SUM(revenue), 2) AS total_revenue
FROM sales
GROUP BY sku, brand, category
ORDER BY total_units_sold DESC
LIMIT 10;


-- QUERY: 04_Monthly_Revenue_Analysis

SELECT
    year,
    month,
    month_name,
    ROUND(SUM(revenue), 2) AS monthly_revenue,
    SUM(units_sold) AS monthly_units_sold
FROM sales
GROUP BY year, month, month_name
ORDER BY year, month;


-- QUERY: 05_Sales_Channel_Performance

SELECT
    channel,
    ROUND(SUM(revenue), 2) AS total_revenue,
    SUM(units_sold) AS total_units_sold,
    ROUND(AVG(revenue), 2) AS average_revenue_per_record
FROM sales
GROUP BY channel
ORDER BY total_revenue DESC;


-- QUERY: 06_Regional_Sales_Performance

SELECT
    region,
    ROUND(SUM(revenue), 2) AS total_revenue,
    SUM(units_sold) AS total_units_sold
FROM sales
GROUP BY region
ORDER BY total_revenue DESC;


-- QUERY: 07_Inventory_Analysis

SELECT
    category,
    ROUND(AVG(stock_available), 2) AS average_stock,
    MIN(stock_available) AS minimum_stock,
    MAX(stock_available) AS maximum_stock,
    SUM(CASE
        WHEN stock_available = 0 THEN 1
        ELSE 0
    END) AS zero_stock_records
FROM sales
GROUP BY category
ORDER BY average_stock ASC;


-- QUERY: 08_Promotion_Performance

SELECT
    CASE
        WHEN CAST(promotion_flag AS INTEGER) = 1
        THEN 'Promotion'
        ELSE 'No Promotion'
    END AS promotion_status,
    COUNT(*) AS total_records,
    SUM(units_sold) AS total_units_sold,
    ROUND(AVG(units_sold), 2) AS average_units_sold,
    ROUND(SUM(revenue), 2) AS total_revenue
FROM sales
GROUP BY CAST(promotion_flag AS INTEGER)
ORDER BY promotion_status;


-- QUERY: 09_Delivery_Performance

SELECT
    channel,
    ROUND(AVG(delivery_days), 2) AS average_delivery_days,
    MIN(delivery_days) AS minimum_delivery_days,
    MAX(delivery_days) AS maximum_delivery_days
FROM sales
GROUP BY channel
ORDER BY average_delivery_days ASC;


-- QUERY: 10_Weekday_Sales_Analysis

SELECT
    day_name,
    SUM(units_sold) AS total_units_sold,
    ROUND(SUM(revenue), 2) AS total_revenue,
    ROUND(AVG(revenue), 2) AS average_revenue
FROM sales
GROUP BY day_of_week, day_name
ORDER BY day_of_week;

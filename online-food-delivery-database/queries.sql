-- Q1. Overall business summary (aggregate functions, views)
SELECT COUNT(*) AS total_orders,
       SUM(cs.status_name = 'Delivered') AS delivered,
       SUM(cs.status_name = 'Cancelled') AS cancelled,
       ROUND(SUM(CASE WHEN cs.status_name = 'Delivered' THEN t.order_total END), 2) AS revenue,
       ROUND(AVG(CASE WHEN cs.status_name = 'Delivered' THEN t.order_total END), 2) AS avg_order_value
FROM orders o
JOIN v_order_current_status cs ON cs.order_id = o.order_id
JOIN v_order_totals t ON t.order_id = o.order_id;

-- Q2. Orders per hour of the day with share of total (window function over aggregate)
SELECT CAST(strftime('%H', ordered_at) AS INTEGER) AS hour_of_day,
       COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_orders
FROM orders
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- Q3. Top 5 peak hours (CTE + RANK)
WITH hourly AS (
    SELECT CAST(strftime('%H', ordered_at) AS INTEGER) AS hour_of_day, COUNT(*) AS orders
    FROM orders
    GROUP BY hour_of_day
)
SELECT hour_of_day, orders, RANK() OVER (ORDER BY orders DESC) AS peak_rank
FROM hourly
ORDER BY peak_rank
LIMIT 5;

-- Q4. Busiest day of the week (CASE + RANK)
WITH daily AS (
    SELECT CASE strftime('%w', ordered_at)
               WHEN '0' THEN 'Sunday' WHEN '1' THEN 'Monday' WHEN '2' THEN 'Tuesday'
               WHEN '3' THEN 'Wednesday' WHEN '4' THEN 'Thursday' WHEN '5' THEN 'Friday'
               ELSE 'Saturday' END AS day_name,
           COUNT(*) AS orders
    FROM orders
    GROUP BY strftime('%w', ordered_at)
)
SELECT day_name, orders, RANK() OVER (ORDER BY orders DESC) AS busy_rank
FROM daily
ORDER BY busy_rank;

-- Q5. Top 10 restaurants by revenue from delivered orders (4-table join + RANK)
SELECT r.restaurant_name, c.cuisine_name,
       COUNT(*) AS delivered_orders,
       ROUND(SUM(t.order_total), 2) AS revenue,
       RANK() OVER (ORDER BY SUM(t.order_total) DESC) AS revenue_rank
FROM orders o
JOIN restaurants r ON r.restaurant_id = o.restaurant_id
JOIN cuisines c ON c.cuisine_id = r.cuisine_id
JOIN v_order_current_status cs ON cs.order_id = o.order_id AND cs.status_name = 'Delivered'
JOIN v_order_totals t ON t.order_id = o.order_id
GROUP BY r.restaurant_id
ORDER BY revenue_rank
LIMIT 10;

-- Q6. Best restaurant in each cuisine by order count (ROW_NUMBER with PARTITION BY)
WITH ranked AS (
    SELECT c.cuisine_name, r.restaurant_name, COUNT(*) AS orders,
           ROW_NUMBER() OVER (PARTITION BY c.cuisine_name ORDER BY COUNT(*) DESC) AS rn
    FROM orders o
    JOIN restaurants r ON r.restaurant_id = o.restaurant_id
    JOIN cuisines c ON c.cuisine_id = r.cuisine_id
    GROUP BY r.restaurant_id
)
SELECT cuisine_name, restaurant_name, orders
FROM ranked
WHERE rn = 1
ORDER BY orders DESC;

-- Q7. Average delivery time overall in minutes (view)
SELECT COUNT(*) AS delivered_orders,
       ROUND(AVG(delivery_minutes), 1) AS avg_minutes,
       MIN(delivery_minutes) AS fastest,
       MAX(delivery_minutes) AS slowest
FROM v_order_times
WHERE delivered_at IS NOT NULL;

-- Q8. Average delivery time per restaurant compared with the overall average (subquery)
SELECT r.restaurant_name,
       COUNT(*) AS deliveries,
       ROUND(AVG(vt.delivery_minutes), 1) AS avg_minutes,
       ROUND(AVG(vt.delivery_minutes) - (SELECT AVG(delivery_minutes) FROM v_order_times), 1) + 0.0 AS vs_overall
FROM v_order_times vt
JOIN orders o ON o.order_id = vt.order_id
JOIN restaurants r ON r.restaurant_id = o.restaurant_id
WHERE vt.delivered_at IS NOT NULL
GROUP BY r.restaurant_id
ORDER BY avg_minutes;

-- Q9. Average delivery time by customer area (5-table join)
SELECT a.area_name, COUNT(*) AS deliveries, ROUND(AVG(vt.delivery_minutes), 1) AS avg_minutes
FROM v_order_times vt
JOIN orders o ON o.order_id = vt.order_id
JOIN customer_addresses ca ON ca.address_id = o.address_id
JOIN areas a ON a.area_id = ca.area_id
WHERE vt.delivered_at IS NOT NULL
GROUP BY a.area_id
ORDER BY avg_minutes;

-- Q10. Average delivery time by hour of the day (does the rush slow delivery?)
SELECT CAST(strftime('%H', placed_at) AS INTEGER) AS hour_of_day,
       COUNT(*) AS deliveries,
       ROUND(AVG(delivery_minutes), 1) AS avg_minutes
FROM v_order_times
WHERE delivered_at IS NOT NULL
GROUP BY hour_of_day
ORDER BY hour_of_day;

-- Q11. Delivery partner leaderboard (JOIN + RANK + DENSE_RANK)
SELECT dp.partner_name, dp.vehicle_type,
       COUNT(*) AS deliveries,
       ROUND(AVG(vt.delivery_minutes), 1) AS avg_minutes,
       RANK() OVER (ORDER BY COUNT(*) DESC) AS volume_rank,
       DENSE_RANK() OVER (ORDER BY AVG(vt.delivery_minutes)) AS speed_rank
FROM v_order_times vt
JOIN orders o ON o.order_id = vt.order_id
JOIN delivery_partners dp ON dp.partner_id = o.partner_id
WHERE vt.delivered_at IS NOT NULL
GROUP BY dp.partner_id
ORDER BY volume_rank
LIMIT 10;

-- Q12. Top 10 customers by spend with spending quartile (NTILE)
WITH spend AS (
    SELECT c.customer_id, c.full_name, COUNT(*) AS orders, ROUND(SUM(t.order_total), 2) AS total_spent
    FROM orders o
    JOIN customer_addresses ca ON ca.address_id = o.address_id
    JOIN customers c ON c.customer_id = ca.customer_id
    JOIN v_order_current_status cs ON cs.order_id = o.order_id AND cs.status_name = 'Delivered'
    JOIN v_order_totals t ON t.order_id = o.order_id
    GROUP BY c.customer_id
),
quartiles AS (
    SELECT *, NTILE(4) OVER (ORDER BY total_spent DESC) AS spend_quartile FROM spend
)
SELECT full_name, orders, total_spent, spend_quartile
FROM quartiles
ORDER BY total_spent DESC
LIMIT 10;

-- Q13. Daily revenue with running total and 7-day moving average (SUM and AVG window frames)
WITH daily AS (
    SELECT date(o.ordered_at) AS order_date, ROUND(SUM(t.order_total), 2) AS revenue
    FROM orders o
    JOIN v_order_current_status cs ON cs.order_id = o.order_id AND cs.status_name = 'Delivered'
    JOIN v_order_totals t ON t.order_id = o.order_id
    GROUP BY date(o.ordered_at)
)
SELECT order_date, revenue,
       ROUND(SUM(revenue) OVER (ORDER BY order_date), 2) AS running_total,
       ROUND(AVG(revenue) OVER (ORDER BY order_date ROWS BETWEEN 6 PRECEDING AND CURRENT ROW), 2) AS moving_avg_7d
FROM daily
ORDER BY order_date;

-- Q14. Day-over-day change in orders (LAG)
WITH daily AS (
    SELECT date(ordered_at) AS order_date, COUNT(*) AS orders
    FROM orders
    GROUP BY date(ordered_at)
)
SELECT order_date, orders,
       LAG(orders) OVER (ORDER BY order_date) AS previous_day,
       orders - LAG(orders) OVER (ORDER BY order_date) AS change
FROM daily
ORDER BY order_date;

-- Q15. Most ordered dish in every restaurant (ROW_NUMBER with PARTITION BY)
WITH dish AS (
    SELECT r.restaurant_name, m.item_name, SUM(oi.quantity) AS units_sold,
           ROW_NUMBER() OVER (PARTITION BY r.restaurant_id ORDER BY SUM(oi.quantity) DESC) AS rn
    FROM order_items oi
    JOIN menu_items m ON m.item_id = oi.item_id
    JOIN restaurants r ON r.restaurant_id = m.restaurant_id
    GROUP BY r.restaurant_id, m.item_id
)
SELECT restaurant_name, item_name, units_sold
FROM dish
WHERE rn = 1
ORDER BY units_sold DESC;

-- Q16. Cancellation rate per restaurant (conditional aggregation + HAVING)
SELECT r.restaurant_name,
       COUNT(*) AS orders,
       SUM(cs.status_name = 'Cancelled') AS cancelled,
       ROUND(100.0 * SUM(cs.status_name = 'Cancelled') / COUNT(*), 1) AS cancel_pct
FROM orders o
JOIN restaurants r ON r.restaurant_id = o.restaurant_id
JOIN v_order_current_status cs ON cs.order_id = o.order_id
GROUP BY r.restaurant_id
HAVING COUNT(*) >= 50
ORDER BY cancel_pct DESC
LIMIT 10;

-- Q17. Payment method share and money collected (JOIN + window function for percentage)
SELECT p.method,
       COUNT(*) AS payments,
       ROUND(SUM(CASE WHEN p.payment_status = 'Paid' THEN t.order_total END), 2) AS amount_collected,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct_of_payments
FROM payments p
JOIN v_order_totals t ON t.order_id = p.order_id
GROUP BY p.method
ORDER BY payments DESC;

-- Q18. Restaurant ratings compared with the overall average rating (JOIN + HAVING + subquery)
SELECT r.restaurant_name,
       COUNT(*) AS reviews,
       ROUND(AVG(rv.rating), 2) AS avg_rating,
       ROUND(AVG(rv.rating) - (SELECT AVG(rating) FROM reviews), 2) + 0.0 AS vs_overall
FROM reviews rv
JOIN orders o ON o.order_id = rv.order_id
JOIN restaurants r ON r.restaurant_id = o.restaurant_id
GROUP BY r.restaurant_id
HAVING COUNT(*) >= 20
ORDER BY avg_rating DESC
LIMIT 10;

-- Q19. Customers who reorder fastest: average days between orders (LAG in a CTE)
WITH customer_orders AS (
    SELECT ca.customer_id, o.ordered_at,
           LAG(o.ordered_at) OVER (PARTITION BY ca.customer_id ORDER BY o.ordered_at) AS previous_order
    FROM orders o
    JOIN customer_addresses ca ON ca.address_id = o.address_id
),
gaps AS (
    SELECT customer_id, julianday(ordered_at) - julianday(previous_order) AS gap_days
    FROM customer_orders
    WHERE previous_order IS NOT NULL
)
SELECT c.full_name, COUNT(*) + 1 AS orders, ROUND(AVG(g.gap_days), 1) AS avg_days_between_orders
FROM gaps g
JOIN customers c ON c.customer_id = g.customer_id
GROUP BY g.customer_id
HAVING COUNT(*) >= 10
ORDER BY avg_days_between_orders
LIMIT 10;

-- Q20. Cuisine of each customer's very first order (FIRST_VALUE)
WITH first_orders AS (
    SELECT DISTINCT ca.customer_id,
           FIRST_VALUE(c.cuisine_name) OVER (PARTITION BY ca.customer_id ORDER BY o.ordered_at) AS first_cuisine
    FROM orders o
    JOIN customer_addresses ca ON ca.address_id = o.address_id
    JOIN restaurants r ON r.restaurant_id = o.restaurant_id
    JOIN cuisines c ON c.cuisine_id = r.cuisine_id
)
SELECT first_cuisine, COUNT(*) AS customers
FROM first_orders
GROUP BY first_cuisine
ORDER BY customers DESC;

-- Q21. Vegetarian and non-vegetarian share of revenue (JOIN + window percentage)
SELECT CASE m.is_veg WHEN 1 THEN 'Vegetarian' ELSE 'Non-vegetarian' END AS food_type,
       SUM(oi.quantity) AS units,
       ROUND(SUM(oi.quantity * oi.unit_price), 2) AS revenue,
       ROUND(100.0 * SUM(oi.quantity * oi.unit_price) / SUM(SUM(oi.quantity * oi.unit_price)) OVER (), 1) AS pct_of_revenue
FROM order_items oi
JOIN menu_items m ON m.item_id = oi.item_id
GROUP BY m.is_veg;

-- Q22. Orders by current status (view)
SELECT status_name, COUNT(*) AS orders
FROM v_order_current_status
GROUP BY status_name
ORDER BY orders DESC;

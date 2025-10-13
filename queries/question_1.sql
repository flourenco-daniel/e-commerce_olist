SELECT *
FROM olist_order_payments_dataset

SELECT *
FROM olist_orders_dataset

ALTER TABLE olist_orders_dataset
ALTER COLUMN order_delivered_carrier_date TYPE TIMESTAMP WITHOUT TIME ZONE
USING order_delivered_carrier_date::TIMESTAMP WITHOUT TIME ZONE;


SELECT COUNT(order_status) as count_status, order_status
FROM olist_orders_dataset
GROUP BY (order_status)

WITH join_orders AS
(SELECT a.order_id, a.payment_value, b.order_delivered_carrier_date, b.order_status
FROM olist_order_payments_dataset AS a
JOIN olist_orders_dataset AS b 
ON a.order_id = b.order_id)

SELECT 
	EXTRACT(MONTH FROM order_delivered_carrier_date) AS delivered_month,
	EXTRACT(YEAR FROM order_delivered_carrier_date) AS delivered_year,
	SUM(payment_value) as invoice,
	order_status
FROM join_orders
GROUP BY
	order_status,
	EXTRACT(MONTH FROM order_delivered_carrier_date),
	EXTRACT(YEAR FROM order_delivered_carrier_date)
ORDER BY
	delivered_month, delivered_year
WHERE order_status = 'delivered'

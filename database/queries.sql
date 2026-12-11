
-- =========================================
-- WIREMIT REPORTING QUERIES
-- =========================================


-- QUERY 1:
-- Find PENDING transfers older than one hour.
-- Include customer and recipient names.

SELECT
    t.id AS transfer_id,
    c.name AS customer_name,
    r.name AS recipient_name,
    t.amount,
    t.fee,
    t.total,
    t.created_at,
    t.status

FROM transfers t

INNER JOIN customers c
    ON t.customer_id = c.id

INNER JOIN recipients r
    ON t.recipient_id = r.id

WHERE t.status = 'PENDING'
  AND t.created_at < CURRENT_TIMESTAMP - INTERVAL '1 hour'

ORDER BY t.created_at ASC;


-- QUERY 2:
-- Calculate total transfer amounts and fees
-- per customer for the current month.
-- Highest total transfer amount first.

SELECT
    c.id AS customer_id,
    c.name AS customer_name,
    SUM(t.amount) AS total_transfer_amount,
    SUM(t.fee) AS total_fees

FROM customers c

INNER JOIN transfers t
    ON c.id = t.customer_id

WHERE t.created_at >= DATE_TRUNC('month', CURRENT_TIMESTAMP)
  AND t.created_at < DATE_TRUNC('month', CURRENT_TIMESTAMP)
                              + INTERVAL '1 month'

GROUP BY c.id, c.name

ORDER BY total_transfer_amount DESC;


-- QUERY 3:
-- Find customers who have never sent a transfer.

SELECT
    c.id,
    c.name,
    c.email

FROM customers c

LEFT JOIN transfers t
    ON c.id = t.customer_id

WHERE t.id IS NULL

ORDER BY c.name;

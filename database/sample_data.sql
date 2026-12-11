
-- =========================================
-- WIREMIT SAMPLE DATA
-- =========================================

INSERT INTO customers (name, email) VALUES
('John Doe', 'john@example.com'),
('Mary Smith', 'mary@example.com'),
('Peter Brown', 'peter@example.com');

INSERT INTO recipients (customer_id, name) VALUES
(1, 'Jane Doe'),
(1, 'David Doe'),
(2, 'Sarah Smith'),
(3, 'Michael Brown');

INSERT INTO transfers (
    customer_id,
    recipient_id,
    amount,
    fee,
    total,
    status,
    created_at
) VALUES

(1, 1, 100.00, 3.00, 103.00, 'PENDING',
 CURRENT_TIMESTAMP - INTERVAL '2 hours'),

(1, 2, 50.00, 2.00, 52.00, 'PAID',
 CURRENT_TIMESTAMP - INTERVAL '1 day'),

(1, 1, 200.00, 6.00, 206.00, 'FAILED',
 CURRENT_TIMESTAMP - INTERVAL '3 days'),

(2, 3, 10.00, 2.00, 12.00, 'PENDING',
 CURRENT_TIMESTAMP - INTERVAL '30 minutes'),

(2, 3, 150.00, 4.50, 154.50, 'PAID',
 CURRENT_TIMESTAMP - INTERVAL '5 days'),

(2, 3, 300.00, 9.00, 309.00, 'CANCELLED',
 CURRENT_TIMESTAMP - INTERVAL '7 days'),

(3, 4, 1000.00, 30.00, 1030.00, 'PAID',
 CURRENT_TIMESTAMP - INTERVAL '10 days'),

(3, 4, 75.00, 2.25, 77.25, 'PENDING',
 CURRENT_TIMESTAMP - INTERVAL '3 hours'),

(1, 2, 25.00, 2.00, 27.00, 'CANCELLED',
 CURRENT_TIMESTAMP - INTERVAL '15 days'),

(2, 3, 500.00, 15.00, 515.00, 'FAILED',
 CURRENT_TIMESTAMP - INTERVAL '20 days');

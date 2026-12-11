PRAGMA foreign_keys = ON;

CREATE TABLE cities (
    city_id     INTEGER PRIMARY KEY,
    city_name   TEXT NOT NULL UNIQUE,
    state       TEXT NOT NULL
);

CREATE TABLE areas (
    area_id     INTEGER PRIMARY KEY,
    area_name   TEXT NOT NULL,
    pincode     TEXT NOT NULL UNIQUE,
    city_id     INTEGER NOT NULL REFERENCES cities (city_id),
    UNIQUE (area_name, city_id)
);

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    full_name   TEXT NOT NULL,
    phone       TEXT NOT NULL UNIQUE,
    email       TEXT UNIQUE,
    signup_date TEXT NOT NULL
);

CREATE TABLE customer_addresses (
    address_id     INTEGER PRIMARY KEY,
    customer_id    INTEGER NOT NULL REFERENCES customers (customer_id),
    area_id        INTEGER NOT NULL REFERENCES areas (area_id),
    street_address TEXT NOT NULL,
    label          TEXT NOT NULL CHECK (label IN ('Home', 'Work', 'Other')),
    is_default     INTEGER NOT NULL DEFAULT 0 CHECK (is_default IN (0, 1))
);

CREATE TABLE cuisines (
    cuisine_id   INTEGER PRIMARY KEY,
    cuisine_name TEXT NOT NULL UNIQUE
);

CREATE TABLE restaurants (
    restaurant_id   INTEGER PRIMARY KEY,
    restaurant_name TEXT NOT NULL UNIQUE,
    area_id         INTEGER NOT NULL REFERENCES areas (area_id),
    cuisine_id      INTEGER NOT NULL REFERENCES cuisines (cuisine_id),
    opens_at        TEXT NOT NULL,
    closes_at       TEXT NOT NULL,
    is_active       INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE menu_items (
    item_id      INTEGER PRIMARY KEY,
    restaurant_id INTEGER NOT NULL REFERENCES restaurants (restaurant_id),
    item_name    TEXT NOT NULL,
    category     TEXT NOT NULL,
    price        REAL NOT NULL CHECK (price > 0),
    is_veg       INTEGER NOT NULL CHECK (is_veg IN (0, 1)),
    is_available INTEGER NOT NULL DEFAULT 1 CHECK (is_available IN (0, 1)),
    UNIQUE (restaurant_id, item_name)
);

CREATE TABLE delivery_partners (
    partner_id   INTEGER PRIMARY KEY,
    partner_name TEXT NOT NULL,
    phone        TEXT NOT NULL UNIQUE,
    vehicle_type TEXT NOT NULL CHECK (vehicle_type IN ('Bike', 'Scooter', 'Bicycle')),
    joined_date  TEXT NOT NULL,
    is_active    INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

CREATE TABLE order_statuses (
    status_id   INTEGER PRIMARY KEY,
    status_name TEXT NOT NULL UNIQUE,
    step_no     INTEGER NOT NULL UNIQUE
);

CREATE TABLE orders (
    order_id      INTEGER PRIMARY KEY,
    address_id    INTEGER NOT NULL REFERENCES customer_addresses (address_id),
    restaurant_id INTEGER NOT NULL REFERENCES restaurants (restaurant_id),
    partner_id    INTEGER REFERENCES delivery_partners (partner_id),
    ordered_at    TEXT NOT NULL,
    delivery_fee  REAL NOT NULL DEFAULT 0 CHECK (delivery_fee >= 0),
    discount      REAL NOT NULL DEFAULT 0 CHECK (discount >= 0)
);

CREATE TABLE order_items (
    order_id   INTEGER NOT NULL REFERENCES orders (order_id),
    item_id    INTEGER NOT NULL REFERENCES menu_items (item_id),
    quantity   INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL CHECK (unit_price > 0),
    PRIMARY KEY (order_id, item_id)
);

CREATE TABLE order_status_history (
    history_id INTEGER PRIMARY KEY,
    order_id   INTEGER NOT NULL REFERENCES orders (order_id),
    status_id  INTEGER NOT NULL REFERENCES order_statuses (status_id),
    changed_at TEXT NOT NULL,
    UNIQUE (order_id, status_id)
);

CREATE TABLE payments (
    payment_id     INTEGER PRIMARY KEY,
    order_id       INTEGER NOT NULL UNIQUE REFERENCES orders (order_id),
    method         TEXT NOT NULL CHECK (method IN ('UPI', 'Card', 'Wallet', 'Cash')),
    payment_status TEXT NOT NULL CHECK (payment_status IN ('Paid', 'Refunded', 'Not Charged')),
    paid_at        TEXT
);

CREATE TABLE reviews (
    review_id   INTEGER PRIMARY KEY,
    order_id    INTEGER NOT NULL UNIQUE REFERENCES orders (order_id),
    rating      INTEGER NOT NULL CHECK (rating BETWEEN 1 AND 5),
    review_text TEXT,
    reviewed_at TEXT NOT NULL
);

CREATE INDEX idx_addresses_customer ON customer_addresses (customer_id);
CREATE INDEX idx_orders_time        ON orders (ordered_at);
CREATE INDEX idx_orders_restaurant  ON orders (restaurant_id);
CREATE INDEX idx_orders_address     ON orders (address_id);
CREATE INDEX idx_orders_partner     ON orders (partner_id);
CREATE INDEX idx_items_restaurant   ON menu_items (restaurant_id);
CREATE INDEX idx_order_items_item   ON order_items (item_id);
CREATE INDEX idx_history_order      ON order_status_history (order_id);

CREATE TRIGGER trg_item_same_restaurant
BEFORE INSERT ON order_items
WHEN (SELECT restaurant_id FROM menu_items WHERE item_id = NEW.item_id)
     <> (SELECT restaurant_id FROM orders WHERE order_id = NEW.order_id)
BEGIN
    SELECT RAISE(ABORT, 'Item does not belong to the restaurant of this order');
END;

CREATE VIEW v_order_totals AS
SELECT o.order_id,
       ROUND(COALESCE(SUM(oi.quantity * oi.unit_price), 0), 2) AS items_total,
       o.delivery_fee,
       o.discount,
       ROUND(COALESCE(SUM(oi.quantity * oi.unit_price), 0) + o.delivery_fee - o.discount, 2) AS order_total
FROM orders o
LEFT JOIN order_items oi ON oi.order_id = o.order_id
GROUP BY o.order_id;

CREATE VIEW v_order_current_status AS
SELECT h.order_id, s.status_name, h.changed_at
FROM order_status_history h
JOIN order_statuses s ON s.status_id = h.status_id
WHERE h.history_id = (
    SELECT h2.history_id
    FROM order_status_history h2
    WHERE h2.order_id = h.order_id
    ORDER BY h2.changed_at DESC, h2.history_id DESC
    LIMIT 1
);

CREATE VIEW v_order_times AS
SELECT order_id, placed_at, delivered_at, cancelled_at,
       ROUND((julianday(delivered_at) - julianday(placed_at)) * 1440, 1) AS delivery_minutes
FROM (
    SELECT h.order_id,
           MIN(CASE WHEN s.status_name = 'Placed'    THEN h.changed_at END) AS placed_at,
           MIN(CASE WHEN s.status_name = 'Delivered' THEN h.changed_at END) AS delivered_at,
           MIN(CASE WHEN s.status_name = 'Cancelled' THEN h.changed_at END) AS cancelled_at
    FROM order_status_history h
    JOIN order_statuses s ON s.status_id = h.status_id
    GROUP BY h.order_id
);

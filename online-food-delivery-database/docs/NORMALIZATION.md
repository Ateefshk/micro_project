# Normalisation: from one flat table to 3NF

## 1. The unnormalised starting point

A first attempt at storing food orders is a single flat sheet, one row per ordered item:

| order_id | order_time | customer_name | customer_phone | customer_address | restaurant_name | restaurant_area | cuisine | item_name | item_price | qty | partner_name | partner_phone | payment_method | status_history |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 101 | 2026-11-02 20:10 | Priya Nair | 98xxxxxx01 | 12, 2nd Cross, HSR | Dum Biryani House | Whitefield | Biryani | Chicken Biryani | 280 | 2 | Rahul Patel | 80xxxxxx11 | UPI | Placed, Accepted, Delivered |

Problems: customer, restaurant and partner details repeat on every row (update anomalies), a restaurant cannot be stored before its first order (insert anomaly), deleting the last order of a customer deletes the customer (delete anomaly), and `status_history` holds several values in one cell.

## 2. First Normal Form (1NF): atomic values, no repeating groups

- `status_history` is split into one row per status change, so each cell holds a single value. This becomes `order_status_history`.
- Each ordered item gets its own row, identified by `(order_id, item_id)`. This becomes `order_items`.
- A customer's several addresses become separate rows instead of a list in one cell. This becomes `customer_addresses`.

## 3. Second Normal Form (2NF): no partial dependency on part of a key

In `order_items`, the key is `(order_id, item_id)`.

- `item_name`, `category` and `price` depend only on `item_id`, so they move to `menu_items`.
- `order_time`, customer, restaurant and partner depend only on `order_id`, so they move to `orders`.
- Only `quantity` and `unit_price` depend on the whole key `(order_id, item_id)` and stay in `order_items`.

## 4. Third Normal Form (3NF): no transitive dependency

A non-key column must depend on the key, the whole key and nothing but the key.

| Transitive dependency removed | Resulting tables |
|---|---|
| `order_id -> address_id -> customer_id -> customer_name, phone` | `orders -> customer_addresses -> customers` |
| `address_id -> area_id -> pincode -> city, state` | `customer_addresses -> areas -> cities` |
| `restaurant_id -> cuisine_id -> cuisine_name` | `restaurants -> cuisines` |
| `restaurant_id -> area_id -> area_name, pincode` | `restaurants -> areas` |
| `order_id -> partner_id -> partner_name, phone, vehicle` | `orders -> delivery_partners` |
| `status_id -> status_name, step_no` | `order_status_history -> order_statuses` |

## 5. Final schema (14 tables, all in 3NF)

| Table | Primary key | Foreign keys | Describes |
|---|---|---|---|
| cities | city_id | | City and state |
| areas | area_id | city_id | Locality and pincode |
| customers | customer_id | | Customer profile |
| customer_addresses | address_id | customer_id, area_id | Saved delivery addresses |
| cuisines | cuisine_id | | Cuisine types |
| restaurants | restaurant_id | area_id, cuisine_id | Restaurants |
| menu_items | item_id | restaurant_id | Dishes and current price |
| delivery_partners | partner_id | | Delivery riders |
| order_statuses | status_id | | Placed, Accepted, Preparing, Picked Up, Delivered, Cancelled |
| orders | order_id | address_id, restaurant_id, partner_id | One customer order |
| order_items | (order_id, item_id) | order_id, item_id | Items and quantity in an order |
| order_status_history | history_id | order_id, status_id | Timeline of an order |
| payments | payment_id | order_id | How and whether an order was paid |
| reviews | review_id | order_id | Rating given after delivery |

## 6. Design decisions worth explaining in a viva

1. **No derived values are stored.** The order total, the current status and the delivery time can all be calculated, so they are not columns. They are exposed through the views `v_order_totals`, `v_order_current_status` and `v_order_times`. This avoids values that can drift out of sync (for example a stored total that no longer matches the items).
2. **`order_items.unit_price` is not a violation.** It records the price at the time of the order. If the menu price changes later, old orders must keep their original price, so this is history, not duplicated data.
3. **`orders.ordered_at` and the "Placed" row in `order_status_history` hold the same moment.** `ordered_at` is kept on `orders` because it is used by almost every analysis query. The sample data records both timestamps consistently; a database query can confirm they are equal for all orders.
4. **A customer's identity is reached through the address** (`orders -> customer_addresses -> customers`), because an order is delivered to a saved address. This keeps one path to the customer and prevents an address that belongs to someone else.
5. **Integrity rules in the database itself:** `CHECK` constraints for ratings (1 to 5), quantities and prices; `UNIQUE` on phone numbers and on one payment and one review per order; and a trigger that rejects an order item from a different restaurant than the order.
6. **Payment method** is a short fixed list enforced by a `CHECK` constraint. It could also be a lookup table; it was kept simple because it has no other attributes.

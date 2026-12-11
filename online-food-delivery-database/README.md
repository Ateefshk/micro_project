# Online Food Delivery Database

A SQL project that models how an order flows from a **customer** to a **restaurant** to a **delivery partner**, normalises the data to **Third Normal Form (3NF)**, and answers business questions with SQL: peak hours, top restaurants and average delivery time.

- **Author:** Ateef Ameer Shaikh (Reg. No. 2023BCSE07AED509)
- **Under the supervision of:** Dr. Prasanth T
- **Institution:** Alliance School of Advanced Computing, Alliance University (Quasar Campus)
- **Context:** AMCAT Winter Training, December 2026, One-Week Analysis Project 2 (DBMS)

## What the project contains

| Requirement | Where it is |
|---|---|
| Identify entities and normalise to 3NF | `docs/NORMALIZATION.md`, `schema.sql` (14 tables) |
| ER diagram | `docs/er_diagram.png` (source: `docs/er_diagram.mmd`) |
| Normalised schema | `schema.sql` |
| Sample data created by the team | `sample_data.sql` (7,761 fictional rows across 14 tables) |
| 15+ SQL queries with joins and window functions | `queries.sql` (22 queries) |
| Order lifecycle history | `order_status_history` table and analysis views |
| Project report | Editable Word report and PDF in `docs/` |
| Peak hours, top restaurants, average delivery time | Queries Q2, Q3, Q5, Q7 to Q11 |

## How an order flows

```
Customer places order  ->  Restaurant accepts  ->  Restaurant prepares food
        |                                                    |
   (payment recorded)                          Delivery partner picks up
        |                                                    |
   Review after delivery  <-  Order delivered  <-------------+

An order can move to "Cancelled" until it is picked up.
```

Every step is a row in `order_status_history`, so the full timeline of any order can be rebuilt, and delivery time is simply `Delivered time - Placed time`.

## ER diagram

![ER diagram](docs/er_diagram.png)

## Database design

14 tables: `cities`, `areas`, `customers`, `customer_addresses`, `cuisines`, `restaurants`, `menu_items`, `delivery_partners`, `order_statuses`, `orders`, `order_items`, `order_status_history`, `payments`, `reviews`.

Three views hide the calculations: `v_order_totals` (items + delivery fee - discount), `v_order_current_status` (latest status of each order) and `v_order_times` (placed, delivered and cancelled times with delivery minutes). No total, status or duration is stored in a table, so nothing can get out of sync. See `docs/NORMALIZATION.md` for the full 1NF to 3NF walk-through.

## Sample data

The ready-made database contains **7,761 rows across 14 tables** (views are excluded). Fictional data, created with `tools/generate_sample_data.py` (fixed random seed, so it is repeatable):

| Item | Count |
|---|---|
| Customers / addresses | 150 / 212 |
| Restaurants / menu items / cuisines | 20 / 160 / 10 |
| Delivery partners | 18 |
| Orders | 725 (1 Oct to 30 Nov 2026) |
| Order items / status changes | 1,806 / 3,538 |
| Payments / reviews | 725 / 380 |

Orders are made more likely at lunch (12 to 14) and dinner (19 to 22), and more on weekends, so the peak-hour analysis has a real pattern to find. About 5.1% of orders are cancelled (37 of 725).

## How to run

You need only **Python 3** (SQLite is built in). No packages to install.

```bash
python setup_database.py     # builds food_delivery.db from schema.sql + sample_data.sql
python run_queries.py        # runs all 22 queries, prints and saves output/query_results.txt
```

Prefer a GUI or the SQLite shell? A ready-made `food_delivery.db` is included. Open it in DB Browser for SQLite, or load the SQL files yourself:

```bash
sqlite3 food_delivery.db < schema.sql
sqlite3 food_delivery.db < sample_data.sql
sqlite3 food_delivery.db < queries.sql
```

The SQL is written for **SQLite 3.25 or newer** (window functions are required). For MySQL, replace `strftime('%H', x)` with `HOUR(x)`, `julianday(a) - julianday(b)` with `TIMESTAMPDIFF`, and `date(x)` with `DATE(x)`.

## The 22 queries

| No. | Question answered |
|---|---|
| Q1 | Overall business summary (aggregate functions, views) |
| Q2 | Orders per hour of the day with share of total (window function over aggregate) |
| Q3 | Top 5 peak hours (CTE + RANK) |
| Q4 | Busiest day of the week (CASE + RANK) |
| Q5 | Top 10 restaurants by revenue from delivered orders (4-table join + RANK) |
| Q6 | Best restaurant in each cuisine by order count (ROW_NUMBER with PARTITION BY) |
| Q7 | Average delivery time overall in minutes (view) |
| Q8 | Average delivery time per restaurant compared with the overall average (subquery) |
| Q9 | Average delivery time by customer area (5-table join) |
| Q10 | Average delivery time by hour of the day (does the rush slow delivery?) |
| Q11 | Delivery partner leaderboard (JOIN + RANK + DENSE_RANK) |
| Q12 | Top 10 customers by spend with spending quartile (NTILE) |
| Q13 | Daily revenue with running total and 7-day moving average (SUM and AVG window frames) |
| Q14 | Day-over-day change in orders (LAG) |
| Q15 | Most ordered dish in every restaurant (ROW_NUMBER with PARTITION BY) |
| Q16 | Cancellation rate per restaurant (conditional aggregation + HAVING) |
| Q17 | Payment method share and money collected (JOIN + window function for percentage) |
| Q18 | Restaurant ratings compared with the overall average rating (JOIN + HAVING + subquery) |
| Q19 | Customers who reorder fastest: average days between orders (LAG in a CTE) |
| Q20 | Cuisine of each customer's very first order (FIRST_VALUE) |
| Q21 | Vegetarian and non-vegetarian share of revenue (JOIN + window percentage) |
| Q22 | Orders by current status (view) |

## Key findings from the sample data

- **Peak hours:** the busiest hour is **8 pm to 9 pm** (117 orders), followed by **9 pm to 10 pm** (86), **12 pm to 1 pm** (83), and **1 pm to 2 pm** (77).
- **Busiest days:** Sunday (144 orders), Friday (122), and Saturday (117).
- **Top restaurant by revenue:** Hyderabad Handi (Rs. 42,340 from delivered orders), followed by Dum Biryani House (Rs. 39,405) and Slice Society (Rs. 38,070).
- **Average delivery time:** **43.0 minutes** (fastest 22.3, slowest 72.8). During the 1 pm, 8 pm, and 9 pm hours, the average is **48.5 minutes**, compared with **39.6 minutes** at other hours.
- **Slowest area:** Hebbal (48.6 minutes on average); fastest: HSR Layout (40.1).
- **Payments:** UPI 46.6%, Card 23.4%, Cash 19.3%, Wallet 10.6%.

These numbers come from fictional sample data, so they show how the queries work and are not real market figures.

## Order status data

Order progression is represented in the `order_statuses` and `order_status_history` tables. The `v_order_current_status` and `v_order_times` views expose each order's latest status and timing for analysis. The project is a database and SQL analysis project; it does not include an interactive order-tracking app.

## Project files

```
online-food-delivery-database/
├── schema.sql                  # tables, constraints, indexes, trigger, views
├── sample_data.sql             # INSERT statements for all tables
├── queries.sql                 # 22 analysis queries
├── setup_database.py           # builds food_delivery.db
├── run_queries.py              # runs queries.sql and saves the results
├── food_delivery.db            # ready-made database
├── tools/
│   └── generate_sample_data.py # creates sample_data.sql (optional)
├── docs/
│   ├── er_diagram.png
│   ├── er_diagram.mmd
│   ├── NORMALIZATION.md
│   ├── Online_Food_Delivery_Database_Report.docx
│   └── Online_Food_Delivery_Database_Report.pdf
└── output/
    └── query_results.txt
```

## Limitations

- The data is generated, so real restaurants and customers would behave differently.
- The sample covers one city and two months.
- Delivery distance is not stored; the area-level analysis (Q9) is used instead.

## Author

**Ateef Ameer Shaikh** - Alliance School of Advanced Computing, Alliance University
Supervisor: **Dr. Prasanth T**


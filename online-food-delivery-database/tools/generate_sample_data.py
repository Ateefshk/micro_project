import os
import random
import sqlite3
from datetime import datetime, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_FILE = os.path.join(ROOT, "schema.sql")
OUTPUT_SQL = os.path.join(ROOT, "sample_data.sql")
NUM_CUSTOMERS = 150
NUM_PARTNERS = 18
NUM_ORDERS = 725
START_DATE = datetime(2026, 10, 1)
NUM_DAYS = 61

random.seed(7)

FIRST_NAMES = ["Aarav", "Vivaan", "Aditya", "Arjun", "Rohan", "Karthik", "Rahul", "Siddharth", "Nikhil", "Varun",
               "Ananya", "Diya", "Isha", "Kavya", "Meera", "Neha", "Priya", "Riya", "Sneha", "Tanvi",
               "Mohammed", "Imran", "Farhan", "Zoya", "Ayesha", "Sana", "Harish", "Ganesh", "Lakshmi", "Deepa",
               "Vikram", "Manoj", "Suresh", "Pooja", "Swati", "Rekha", "Naveen", "Pranav", "Shreya", "Tarun"]
LAST_NAMES = ["Sharma", "Reddy", "Nair", "Iyer", "Gowda", "Patel", "Singh", "Khan", "Rao", "Menon",
              "Kulkarni", "Shetty", "Bhat", "Joshi", "Mehta", "Das", "Pillai", "Verma", "Naidu", "Hegde"]

AREAS = [("Koramangala", "560034"), ("Indiranagar", "560038"), ("HSR Layout", "560102"), ("Whitefield", "560066"),
         ("Jayanagar", "560011"), ("Electronic City", "560100"), ("Marathahalli", "560037"), ("BTM Layout", "560076"),
         ("Yelahanka", "560064"), ("Hebbal", "560024")]

CUISINES = ["North Indian", "South Indian", "Chinese", "Biryani", "Pizza", "Burgers", "Desserts", "Street Food",
            "Healthy", "Beverages"]

MENUS = {
    "North Indian": [("Paneer Butter Masala", "Main", 260, 1), ("Dal Makhani", "Main", 220, 1), ("Butter Chicken", "Main", 320, 0),
                     ("Chicken Tikka", "Starter", 280, 0), ("Butter Naan", "Bread", 45, 1), ("Garlic Naan", "Bread", 60, 1),
                     ("Jeera Rice", "Rice", 150, 1), ("Gulab Jamun", "Dessert", 90, 1)],
    "South Indian": [("Masala Dosa", "Tiffin", 110, 1), ("Idli Vada", "Tiffin", 90, 1), ("Ghee Pongal", "Tiffin", 100, 1),
                     ("Filter Coffee", "Beverage", 50, 1), ("Mysore Bonda", "Snack", 80, 1), ("Rava Dosa", "Tiffin", 120, 1),
                     ("Curd Rice", "Rice", 90, 1), ("Kesari Bath", "Dessert", 70, 1)],
    "Chinese": [("Veg Hakka Noodles", "Noodles", 170, 1), ("Chicken Fried Rice", "Rice", 210, 0), ("Chilli Chicken", "Starter", 250, 0),
                ("Gobi Manchurian", "Starter", 190, 1), ("Veg Spring Rolls", "Starter", 150, 1), ("Hot and Sour Soup", "Soup", 120, 1),
                ("Schezwan Noodles", "Noodles", 190, 1), ("Paneer Chilli", "Starter", 230, 1)],
    "Biryani": [("Chicken Biryani", "Biryani", 280, 0), ("Mutton Biryani", "Biryani", 380, 0), ("Veg Biryani", "Biryani", 220, 1),
                ("Egg Biryani", "Biryani", 230, 0), ("Raita", "Side", 50, 1), ("Chicken 65", "Starter", 240, 0),
                ("Mirchi Ka Salan", "Side", 90, 1), ("Double Ka Meetha", "Dessert", 110, 1)],
    "Pizza": [("Margherita Pizza", "Pizza", 249, 1), ("Farmhouse Pizza", "Pizza", 329, 1), ("Pepperoni Pizza", "Pizza", 399, 0),
              ("Garlic Bread", "Side", 129, 1), ("Pasta Alfredo", "Pasta", 249, 1), ("Chicken Supreme Pizza", "Pizza", 429, 0),
              ("Choco Lava Cake", "Dessert", 99, 1), ("Cold Drink", "Beverage", 60, 1)],
    "Burgers": [("Veg Burger", "Burger", 129, 1), ("Chicken Burger", "Burger", 169, 0), ("Cheese Burger", "Burger", 159, 1),
                ("French Fries", "Side", 99, 1), ("Chicken Wings", "Starter", 219, 0), ("Paneer Wrap", "Wrap", 149, 1),
                ("Chicken Wrap", "Wrap", 179, 0), ("Chocolate Shake", "Beverage", 129, 1)],
    "Desserts": [("Chocolate Brownie", "Dessert", 120, 1), ("Red Velvet Pastry", "Dessert", 110, 1), ("Ice Cream Sundae", "Dessert", 150, 1),
                 ("Cheesecake Slice", "Dessert", 180, 1), ("Waffle with Chocolate", "Dessert", 160, 1), ("Rasmalai", "Dessert", 130, 1),
                 ("Tiramisu Cup", "Dessert", 190, 1), ("Cookie Box", "Dessert", 140, 1)],
    "Street Food": [("Pani Puri", "Chaat", 60, 1), ("Pav Bhaji", "Main", 130, 1), ("Vada Pav", "Snack", 40, 1),
                    ("Masala Puri", "Chaat", 70, 1), ("Aloo Tikki Chaat", "Chaat", 90, 1), ("Dahi Puri", "Chaat", 80, 1),
                    ("Samosa Plate", "Snack", 50, 1), ("Egg Roll", "Roll", 90, 0)],
    "Healthy": [("Quinoa Salad Bowl", "Bowl", 240, 1), ("Grilled Chicken Salad", "Bowl", 290, 0), ("Oats Smoothie", "Beverage", 160, 1),
                ("Fruit Bowl", "Bowl", 140, 1), ("Whole Wheat Paneer Wrap", "Wrap", 190, 1), ("Sprouts Chaat", "Snack", 110, 1),
                ("Avocado Toast", "Snack", 220, 1), ("Green Detox Juice", "Beverage", 120, 1)],
    "Beverages": [("Cold Coffee", "Coffee", 130, 1), ("Mango Lassi", "Lassi", 110, 1), ("Masala Chai", "Tea", 40, 1),
                  ("Fresh Lime Soda", "Cooler", 70, 1), ("Oreo Shake", "Shake", 160, 1), ("Mojito", "Cooler", 120, 1),
                  ("Iced Tea", "Tea", 100, 1), ("Hot Chocolate", "Coffee", 150, 1)],
}

RESTAURANTS = [
    ("Spice Route Kitchen", "North Indian", "Koramangala", 9), ("Tandoor Tales", "North Indian", "Indiranagar", 7),
    ("Dosa Darbar", "South Indian", "Jayanagar", 8), ("Idli Junction", "South Indian", "HSR Layout", 6),
    ("Wok This Way", "Chinese", "Marathahalli", 7), ("Noodle Nest", "Chinese", "BTM Layout", 5),
    ("Dum Biryani House", "Biryani", "Whitefield", 10), ("Hyderabad Handi", "Biryani", "Electronic City", 8),
    ("Slice Society", "Pizza", "Koramangala", 8), ("Crust and Co", "Pizza", "Hebbal", 5),
    ("Burger Barn", "Burgers", "Indiranagar", 7), ("Patty Point", "Burgers", "Yelahanka", 4),
    ("Sweet Tooth Studio", "Desserts", "HSR Layout", 5), ("Cake Corner", "Desserts", "Jayanagar", 4),
    ("Chaat Gali", "Street Food", "Marathahalli", 5), ("Roadside Rolls", "Street Food", "BTM Layout", 4),
    ("Green Bowl", "Healthy", "Whitefield", 4), ("Fit Fork", "Healthy", "Koramangala", 5),
    ("Chai Break", "Beverages", "Indiranagar", 5), ("Juice Junction", "Beverages", "Electronic City", 3),
]

HOUR_WEIGHTS = {10: 2, 11: 4, 12: 9, 13: 10, 14: 6, 15: 3, 16: 3, 17: 4, 18: 6, 19: 10, 20: 12, 21: 10, 22: 5, 23: 1}
DAY_WEIGHTS = {0: 0.9, 1: 0.85, 2: 0.9, 3: 0.95, 4: 1.2, 5: 1.4, 6: 1.35}

STREETS = ["1st Main Road", "2nd Cross", "5th Block", "12th Main", "Church Street", "Park Road", "Lake View Road",
           "Temple Street", "MG Road Lane", "Station Road"]
REVIEW_GOOD = ["Tasty food and quick delivery", "Great taste, well packed", "Hot food, delivered on time", "Loved it, will order again"]
REVIEW_OK = ["Food was fine", "Average experience", "Okay taste, a bit slow"]
REVIEW_BAD = ["Delivery took too long", "Food arrived cold", "Not worth the wait"]


def weighted_hour():
    hours = list(HOUR_WEIGHTS.keys())
    return random.choices(hours, weights=list(HOUR_WEIGHTS.values()))[0]


def random_day():
    days = [START_DATE + timedelta(days=i) for i in range(NUM_DAYS)]
    weights = [DAY_WEIGHTS[d.weekday()] for d in days]
    return random.choices(days, weights=weights)[0]


def stamp(dt):
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def create_tables(conn):
    with open(SCHEMA_FILE) as f:
        conn.executescript(f.read())


def load_reference_data(conn):
    conn.execute("INSERT INTO cities VALUES (1, 'Bengaluru', 'Karnataka')")
    for i, (name, pin) in enumerate(AREAS, start=1):
        conn.execute("INSERT INTO areas VALUES (?, ?, ?, 1)", (i, name, pin))
    for i, name in enumerate(CUISINES, start=1):
        conn.execute("INSERT INTO cuisines VALUES (?, ?)", (i, name))
    statuses = ["Placed", "Accepted", "Preparing", "Picked Up", "Delivered", "Cancelled"]
    for i, name in enumerate(statuses, start=1):
        conn.execute("INSERT INTO order_statuses VALUES (?, ?, ?)", (i, name, i))


def load_restaurants_and_menus(conn):
    area_ids = {name: i for i, (name, _) in enumerate(AREAS, start=1)}
    cuisine_ids = {name: i for i, name in enumerate(CUISINES, start=1)}
    weights = {}
    item_id = 1
    for rid, (name, cuisine, area, weight) in enumerate(RESTAURANTS, start=1):
        conn.execute("INSERT INTO restaurants VALUES (?, ?, ?, ?, '10:00', '23:30', 1)",
                     (rid, name, area_ids[area], cuisine_ids[cuisine]))
        weights[rid] = weight
        for item_name, category, price, veg in MENUS[cuisine]:
            final_price = round(price * random.uniform(0.92, 1.12) / 5) * 5
            conn.execute("INSERT INTO menu_items VALUES (?, ?, ?, ?, ?, ?, 1)",
                         (item_id, rid, item_name, category, final_price, veg))
            item_id += 1
    return weights


def load_customers(conn):
    used_phones = set()
    customer_area = {}
    address_id = 1
    for cid in range(1, NUM_CUSTOMERS + 1):
        name = random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)
        phone = "9" + "".join(random.choice("0123456789") for _ in range(9))
        while phone in used_phones:
            phone = "9" + "".join(random.choice("0123456789") for _ in range(9))
        used_phones.add(phone)
        email = name.lower().replace(" ", ".") + str(cid) + "@example.com"
        signup = START_DATE - timedelta(days=random.randint(1, 400))
        conn.execute("INSERT INTO customers VALUES (?, ?, ?, ?, ?)", (cid, name, phone, email, signup.strftime("%Y-%m-%d")))
        home_area = random.randint(1, len(AREAS))
        conn.execute("INSERT INTO customer_addresses VALUES (?, ?, ?, ?, 'Home', 1)",
                     (address_id, cid, home_area, str(random.randint(1, 99)) + ", " + random.choice(STREETS)))
        customer_area[cid] = [address_id]
        address_id += 1
        if random.random() < 0.4:
            work_area = random.randint(1, len(AREAS))
            conn.execute("INSERT INTO customer_addresses VALUES (?, ?, ?, ?, 'Work', 0)",
                         (address_id, cid, work_area, str(random.randint(1, 99)) + ", " + random.choice(STREETS)))
            customer_area[cid].append(address_id)
            address_id += 1
    return customer_area


def load_partners(conn):
    used_phones = set()
    for pid in range(1, NUM_PARTNERS + 1):
        name = random.choice(FIRST_NAMES) + " " + random.choice(LAST_NAMES)
        phone = "8" + "".join(random.choice("0123456789") for _ in range(9))
        while phone in used_phones:
            phone = "8" + "".join(random.choice("0123456789") for _ in range(9))
        used_phones.add(phone)
        vehicle = random.choices(["Bike", "Scooter", "Bicycle"], weights=[60, 35, 5])[0]
        joined = START_DATE - timedelta(days=random.randint(30, 700))
        conn.execute("INSERT INTO delivery_partners VALUES (?, ?, ?, ?, ?, 1)", (pid, name, phone, vehicle, joined.strftime("%Y-%m-%d")))


def load_orders(conn, restaurant_weights, customer_addresses):
    menu = {}
    for rid, item_id, price in conn.execute("SELECT restaurant_id, item_id, price FROM menu_items"):
        menu.setdefault(rid, []).append((item_id, price))
    restaurant_area = dict(conn.execute("SELECT restaurant_id, area_id FROM restaurants"))
    address_area = dict(conn.execute("SELECT address_id, area_id FROM customer_addresses"))
    customer_ids = list(customer_addresses.keys())
    customer_weights = [random.choice([1, 1, 2, 3, 5]) for _ in customer_ids]
    rest_ids = list(restaurant_weights.keys())
    rest_weights = [restaurant_weights[r] for r in rest_ids]
    methods = ["UPI", "Card", "Wallet", "Cash"]
    method_weights = [45, 25, 10, 20]

    orders = []
    for _ in range(NUM_ORDERS):
        day = random_day()
        placed = day.replace(hour=weighted_hour(), minute=random.randint(0, 59), second=random.randint(0, 59))
        orders.append(placed)
    orders.sort()

    history_id = 1
    payment_id = 1
    review_id = 1
    for order_id, placed in enumerate(orders, start=1):
        customer = random.choices(customer_ids, weights=customer_weights)[0]
        address = random.choice(customer_addresses[customer])
        restaurant = random.choices(rest_ids, weights=rest_weights)[0]
        chosen = random.sample(menu[restaurant], random.randint(1, 4))
        subtotal = 0
        lines = []
        for item_id, price in chosen:
            qty = random.choices([1, 2, 3], weights=[65, 28, 7])[0]
            lines.append((item_id, qty, price))
            subtotal += qty * price
        fee = 0 if subtotal >= 500 else random.choice([30, 40])
        discount = random.choices([0, 30, 50, 75], weights=[75, 10, 10, 5])[0]
        cancelled = random.random() < 0.05
        partner = None if cancelled else random.randint(1, NUM_PARTNERS)

        conn.execute("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)",
                     (order_id, address, restaurant, partner, stamp(placed), fee, discount))
        for item_id, qty, price in lines:
            conn.execute("INSERT INTO order_items VALUES (?, ?, ?, ?)", (order_id, item_id, qty, price))

        distance = abs(restaurant_area[restaurant] - address_area[address])
        accepted = placed + timedelta(minutes=random.randint(1, 4), seconds=random.randint(0, 59))
        history = [(1, placed)]
        if cancelled:
            if random.random() < 0.5:
                history.append((6, placed + timedelta(minutes=random.randint(1, 5))))
            else:
                history.append((2, accepted))
                history.append((6, accepted + timedelta(minutes=random.randint(1, 6))))
            delivered = None
        else:
            preparing = accepted + timedelta(minutes=random.randint(1, 3))
            rush = 1.25 if placed.hour in (13, 20, 21) else 1.0
            picked = preparing + timedelta(minutes=random.randint(8, 22) * rush, seconds=random.randint(0, 59))
            travel = (7 + distance * 1.6 + random.randint(0, 14)) * rush
            delivered = picked + timedelta(minutes=travel)
            history += [(2, accepted), (3, preparing), (4, picked), (5, delivered)]
        for status_id, when in history:
            conn.execute("INSERT INTO order_status_history VALUES (?, ?, ?, ?)", (history_id, order_id, status_id, stamp(when)))
            history_id += 1

        method = random.choices(methods, weights=method_weights)[0]
        if cancelled:
            status = "Not Charged" if method == "Cash" else "Refunded"
            paid_at = None if method == "Cash" else stamp(placed)
        else:
            status = "Paid"
            paid_at = stamp(delivered) if method == "Cash" else stamp(placed)
        conn.execute("INSERT INTO payments VALUES (?, ?, ?, ?, ?)", (payment_id, order_id, method, status, paid_at))
        payment_id += 1

        if not cancelled and random.random() < 0.55:
            minutes = (delivered - placed).total_seconds() / 60
            score = 4.4 - (minutes - 35) / 18 + random.uniform(-1.0, 0.8)
            rating = max(1, min(5, round(score)))
            text = random.choice(REVIEW_GOOD if rating >= 4 else REVIEW_OK if rating == 3 else REVIEW_BAD)
            conn.execute("INSERT INTO reviews VALUES (?, ?, ?, ?, ?)",
                         (review_id, order_id, rating, text, stamp(delivered + timedelta(minutes=random.randint(5, 120)))))
            review_id += 1


TABLE_ORDER = ["cities", "areas", "customers", "customer_addresses", "cuisines", "restaurants", "menu_items",
               "delivery_partners", "order_statuses", "orders", "order_items", "order_status_history", "payments", "reviews"]
ROWS_PER_INSERT = 200


def sql_value(value):
    if value is None:
        return "NULL"
    if isinstance(value, str):
        return "'" + value.replace("'", "''") + "'"
    return repr(value)


def export_sql(conn):
    with open(OUTPUT_SQL, "w") as f:
        for table in TABLE_ORDER:
            cursor = conn.execute("SELECT * FROM " + table + " ORDER BY 1")
            columns = [d[0] for d in cursor.description]
            rows = cursor.fetchall()
            for start in range(0, len(rows), ROWS_PER_INSERT):
                chunk = rows[start:start + ROWS_PER_INSERT]
                values = ",\n".join("    (" + ", ".join(sql_value(v) for v in row) + ")" for row in chunk)
                f.write(f"INSERT INTO {table} ({', '.join(columns)}) VALUES\n{values};\n\n")


def main():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")
    create_tables(conn)
    load_reference_data(conn)
    weights = load_restaurants_and_menus(conn)
    addresses = load_customers(conn)
    load_partners(conn)
    load_orders(conn, weights, addresses)
    conn.commit()
    export_sql(conn)
    for table in TABLE_ORDER:
        count = conn.execute("SELECT COUNT(*) FROM " + table).fetchone()[0]
        print(f"{table:<22} {count:>6} rows")
    conn.close()
    print("\nSample data written to", OUTPUT_SQL)


if __name__ == "__main__":
    main()


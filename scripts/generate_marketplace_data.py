
import csv
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

from faker import Faker

fake = Faker("en_IN")
Faker.seed(42)
random.seed(42)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source"

NOW = datetime.now(timezone.utc)

CITIES = [
    "Hyderabad", "Bengaluru", "Mumbai", "Chennai",
    "Delhi", "Pune", "Kolkata", "Ahmedabad",
    "Jaipur", "Kochi"
]

CUISINES = [
    "Indian", "Chinese", "Italian", "Mexican",
    "Continental", "South Indian", "Fast Food"
]

PAYMENT_METHODS = ["UPI", "Credit Card", "Debit Card", "Cash"]
ORDER_STATUSES = [
    "DELIVERED", "DELIVERED", "DELIVERED",
    "CANCELLED", "IN_PROGRESS", "PLACED"
]


def write_csv(dataset, rows):
    folder = SOURCE / dataset
    folder.mkdir(parents=True, exist_ok=True)

    if not rows:
        return

    path = folder / f"{dataset}.csv"

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    print(f"{dataset}: {len(rows)} records generated")


def write_jsonl(dataset, rows):
    folder = SOURCE / dataset
    folder.mkdir(parents=True, exist_ok=True)

    path = folder / f"{dataset}.jsonl"

    with path.open("w", encoding="utf-8") as file:
        for row in rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")

    print(f"{dataset}: {len(rows)} JSONL records generated")


def random_timestamp():
    days_ago = random.randint(0, 180)
    return (
        NOW - timedelta(
            days=days_ago,
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59)
        )
    )


def generate_locations():
    rows = []

    for i, city in enumerate(CITIES, start=1):
        rows.append({
            "location_id": f"LOC{i:03d}",
            "city": city,
            "state": fake.state(),
            "country": "India",
            "postal_code": fake.postcode()
        })

    write_csv("locations", rows)
    return rows


def generate_customers():
    rows = []

    for i in range(1, 1001):
        rows.append({
            "customer_id": f"CUST{i:05d}",
            "customer_name": fake.name(),
            "email": f"customer{i}@example.com",
            "phone": fake.phone_number(),
            "city": random.choice(CITIES),
            "signup_date": random_timestamp().date().isoformat(),
            "customer_segment": random.choice(
                ["REGULAR", "PREMIUM", "VIP"]
            ),
            "is_active": random.choice([True, True, True, False]),
            "updated_at": NOW.isoformat()
        })

    write_csv("customers", rows)
    return rows


def generate_restaurants():
    rows = []

    for i in range(1, 101):
        rows.append({
            "restaurant_id": f"REST{i:04d}",
            "restaurant_name": fake.company() + " Kitchen",
            "cuisine": random.choice(CUISINES),
            "city": random.choice(CITIES),
            "rating": round(random.uniform(2.5, 5.0), 2),
            "is_active": random.choice([True, True, True, False]),
            "created_at": random_timestamp().isoformat(),
            "updated_at": NOW.isoformat()
        })

    write_csv("restaurants", rows)
    return rows


def generate_menu_items(restaurants):
    rows = []
    food_names = [
        "Chicken Biryani", "Paneer Butter Masala",
        "Veg Fried Rice", "Masala Dosa", "Margherita Pizza",
        "Chicken Burger", "Butter Naan", "Pasta Alfredo",
        "Veg Manchurian", "Chocolate Brownie"
    ]

    item_id = 1

    for restaurant in restaurants:
        for _ in range(10):
            rows.append({
                "menu_item_id": f"ITEM{item_id:05d}",
                "restaurant_id": restaurant["restaurant_id"],
                "item_name": random.choice(food_names),
                "category": random.choice(
                    ["STARTER", "MAIN COURSE", "DESSERT", "BEVERAGE"]
                ),
                "price": round(random.uniform(80, 850), 2),
                "is_available": random.choice([True, True, True, False]),
                "updated_at": NOW.isoformat()
            })
            item_id += 1

    write_csv("menu_items", rows)
    return rows


def generate_drivers():
    rows = []

    for i in range(1, 201):
        rows.append({
            "driver_id": f"DRV{i:04d}",
            "driver_name": fake.name(),
            "city": random.choice(CITIES),
            "vehicle_type": random.choice(
                ["BIKE", "SCOOTER", "BICYCLE"]
            ),
            "is_active": random.choice([True, True, False]),
            "updated_at": NOW.isoformat()
        })

    write_csv("drivers", rows)
    return rows


def generate_orders(customers, restaurants):
    rows = []

    for i in range(1, 10001):
        created = random_timestamp()
        status = random.choice(ORDER_STATUSES)

        rows.append({
            "order_id": f"ORD{i:06d}",
            "customer_id": random.choice(customers)["customer_id"],
            "restaurant_id": random.choice(restaurants)["restaurant_id"],
            "order_date": created.isoformat(),
            "order_status": status,
            "delivery_address": fake.address().replace("\n", ", "),
            "discount_amount": round(random.uniform(0, 150), 2),
            "updated_at": created.isoformat()
        })

    write_csv("orders", rows)
    return rows



def generate_order_items(orders, menu_items):
    rows = []
    item_id = 1

    # Group menu items by restaurant
    restaurant_menus = {}

    for menu in menu_items:
        restaurant_id = menu["restaurant_id"]
        restaurant_menus.setdefault(restaurant_id, []).append(menu)

    for order in orders:
        # Only select items from the restaurant receiving the order
        available_items = restaurant_menus[order["restaurant_id"]]

        selected = random.sample(
            available_items,
            random.randint(1, min(4, len(available_items)))
        )

        for menu in selected:
            quantity = random.randint(1, 3)

            rows.append({
                "order_item_id": f"OI{item_id:07d}",
                "order_id": order["order_id"],
                "menu_item_id": menu["menu_item_id"],
                "quantity": quantity,
                "unit_price": menu["price"],
                "line_total": round(quantity * menu["price"], 2)
            })

            item_id += 1

    write_csv("order_items", rows)
    return rows


def generate_payments(orders, order_items):
    totals = {}

    for item in order_items:
        totals[item["order_id"]] = (
            totals.get(item["order_id"], 0) + item["line_total"]
        )

    rows = []

    for i, order in enumerate(orders, start=1):
        amount = max(
            0,
            totals.get(order["order_id"], 0) - order["discount_amount"]
        )

        rows.append({
            "payment_id": f"PAY{i:06d}",
            "order_id": order["order_id"],
            "payment_method": random.choice(PAYMENT_METHODS),
            "payment_amount": round(amount, 2),
            "payment_status": (
                "SUCCESS" if order["order_status"] != "CANCELLED"
                else random.choice(["REFUNDED", "FAILED"])
            ),
            "payment_timestamp": order["order_date"],
            "updated_at": NOW.isoformat()
        })

    write_csv("payments", rows)
    return rows


def generate_deliveries(orders, drivers):
    rows = []

    for i, order in enumerate(orders, start=1):
        created = datetime.fromisoformat(order["order_date"])
        status = order["order_status"]

        delivery_minutes = random.randint(15, 90)
        delivered_at = (
            created + timedelta(minutes=delivery_minutes)
            if status == "DELIVERED" else None
        )

        rows.append({
            "delivery_id": f"DEL{i:06d}",
            "order_id": order["order_id"],
            "driver_id": random.choice(drivers)["driver_id"],
            "delivery_status": status,
            "pickup_time": (
                created + timedelta(minutes=10)
            ).isoformat(),
            "delivery_time": (
                delivered_at.isoformat() if delivered_at else None
            ),
            "delivery_duration_minutes": (
                delivery_minutes if delivered_at else None
            ),
            "updated_at": NOW.isoformat()
        })

    write_jsonl("deliveries", rows)
    return rows


def generate_reviews(orders):
    rows = []
    review_id = 1

    for order in orders:
        if order["order_status"] != "DELIVERED":
            continue

        if random.random() > 0.35:
            continue

        rows.append({
            "review_id": f"REV{review_id:06d}",
            "order_id": order["order_id"],
            "customer_id": order["customer_id"],
            "rating": random.randint(1, 5),
            "review_text": fake.sentence(),
            "review_date": random_timestamp().isoformat()
        })
        review_id += 1

    write_csv("reviews", rows)
    return rows


def main():
    print("\nGenerating Uber Eats Marketplace datasets...\n")

    locations = generate_locations()
    customers = generate_customers()
    restaurants = generate_restaurants()
    menu_items = generate_menu_items(restaurants)
    drivers = generate_drivers()
    orders = generate_orders(customers, restaurants)
    order_items = generate_order_items(orders, menu_items)
    payments = generate_payments(orders, order_items)
    deliveries = generate_deliveries(orders, drivers)
    reviews = generate_reviews(orders)

    print("\nDATA GENERATION COMPLETED")
    print(f"Total datasets: 10")
    print(f"Total orders: {len(orders)}")
    print(f"Total order items: {len(order_items)}")
    print(f"Total reviews: {len(reviews)}")
    print(f"Output directory: {SOURCE}")


if __name__ == "__main__":
    main()

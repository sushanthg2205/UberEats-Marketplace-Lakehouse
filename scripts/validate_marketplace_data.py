
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "source"

results = []


def check(name, passed, details):
    results.append({
        "validation": name,
        "status": "PASS" if passed else "FAIL",
        "details": details
    })


def read_csv(dataset):
    if dataset == "deliveries":
        path = SOURCE / dataset / f"{dataset}.jsonl"
        return pd.read_json(path, lines=True)

    path = SOURCE / dataset / f"{dataset}.csv"
    return pd.read_csv(path)

def validate_primary_key(dataset, column):
    df = read_csv(dataset)

    duplicates = int(df[column].duplicated().sum())
    nulls = int(df[column].isna().sum())

    check(
        f"{dataset} primary key",
        duplicates == 0 and nulls == 0,
        f"Rows={len(df)}, duplicates={duplicates}, nulls={nulls}"
    )


def validate_foreign_key(child, child_key, parent, parent_key):
    child_df = read_csv(child)
    parent_df = read_csv(parent)

    invalid = int(
        (~child_df[child_key].isin(parent_df[parent_key])).sum()
    )

    check(
        f"{child}.{child_key} -> {parent}.{parent_key}",
        invalid == 0,
        f"Invalid references={invalid}"
    )


def main():
    print("\nMARKETPLACE DATA VALIDATION\n")

    primary_keys = {
        "customers": "customer_id",
        "restaurants": "restaurant_id",
        "menu_items": "menu_item_id",
        "drivers": "driver_id",
        "locations": "location_id",
        "orders": "order_id",
        "order_items": "order_item_id",
        "payments": "payment_id",
        "deliveries": "delivery_id",
        "reviews": "review_id"
    }

    for dataset, key in primary_keys.items():
        validate_primary_key(dataset, key)

    relationships = [
        ("orders", "customer_id", "customers", "customer_id"),
        ("orders", "restaurant_id", "restaurants", "restaurant_id"),
        ("menu_items", "restaurant_id", "restaurants", "restaurant_id"),
        ("order_items", "order_id", "orders", "order_id"),
        ("order_items", "menu_item_id", "menu_items", "menu_item_id"),
        ("payments", "order_id", "orders", "order_id"),
        ("deliveries", "order_id", "orders", "order_id"),
        ("deliveries", "driver_id", "drivers", "driver_id"),
        ("reviews", "order_id", "orders", "order_id"),
        ("reviews", "customer_id", "customers", "customer_id")
    ]

    for relationship in relationships:
        validate_foreign_key(*relationship)

    # Restaurant and menu consistency
    orders = read_csv("orders")
    items = read_csv("order_items")
    menus = read_csv("menu_items")

    joined = (
        items
        .merge(orders[["order_id", "restaurant_id"]], on="order_id")
        .merge(
            menus[["menu_item_id", "restaurant_id"]],
            on="menu_item_id",
            suffixes=("_order", "_menu")
        )
    )

    mismatches = int(
        (joined["restaurant_id_order"] != joined["restaurant_id_menu"]).sum()
    )

    check(
        "Order item restaurant consistency",
        mismatches == 0,
        f"Restaurant mismatches={mismatches}"
    )

    # Positive quantity and price
    invalid_items = int(
        ((items["quantity"] <= 0) | (items["unit_price"] < 0)).sum()
    )

    check(
        "Order item quantity and price",
        invalid_items == 0,
        f"Invalid rows={invalid_items}"
    )

    # Rating validation
    reviews = read_csv("reviews")
    invalid_ratings = int(
        (~reviews["rating"].between(1, 5)).sum()
    )

    check(
        "Review rating range",
        invalid_ratings == 0,
        f"Invalid ratings={invalid_ratings}"
    )

    # JSONL validation
    delivery_path = SOURCE / "deliveries" / "deliveries.jsonl"

    try:
        with delivery_path.open(encoding="utf-8") as file:
            delivery_records = [json.loads(line) for line in file]

        check(
            "Delivery JSONL structure",
            len(delivery_records) == 10000,
            f"Valid JSON records={len(delivery_records)}"
        )
    except (json.JSONDecodeError, OSError) as error:
        check("Delivery JSONL structure", False, str(error))

    # Display results
    report = pd.DataFrame(results)

    print(report.to_string(index=False))

    passed = int((report["status"] == "PASS").sum())
    failed = int((report["status"] == "FAIL").sum())

    print("\nVALIDATION SUMMARY")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Total: {len(report)}")

    report.to_csv(
        ROOT / "data" / "validation_report.csv",
        index=False
    )

    if failed:
        raise SystemExit("DATA VALIDATION FAILED")

    print("\nALL DATA VALIDATIONS PASSED!")


if __name__ == "__main__":
    main()

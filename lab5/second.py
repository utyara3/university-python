import csv
import json

VALID_STATUSES = {"completed", "cancelled", "pending"}
ORDER_FIELDS = ["order_id", "customer_id", "date", "status"]


def load_customers(path: str) -> dict[int, dict]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise TypeError(f"'{path}' must contains list")

    customers = {}
    for item in data:
        try:
            cid = int(item["id"])
            item["id"] = cid
        except (KeyError, TypeError, ValueError) as e:
            raise ValueError(f"Invalid customer: {item!r}") from e

        if cid in customers:
            raise ValueError(f"User ID duplicate: {cid}")

        customers[cid] = item

    return customers


def load_orders(path: str) -> list[dict[str, int | str]]:
    orders = []

    with open(path, "r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != ORDER_FIELDS:
            raise ValueError(f"Invalid headers in orders.csv: {reader.fieldnames}")

        for i, row in enumerate(reader, start=2):
            try:
                order_id = int(row["order_id"])
                customer_id = int(row["customer_id"])
            except (KeyError, ValueError) as e:
                raise ValueError(f"Order in row: {e}") from e

            if row["status"] not in VALID_STATUSES:
                raise ValueError(f"Row {i}: unknown status {row['status']!r}")

            orders.append(
                {
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "date": row["date"],
                    "status": row["status"],
                }
            )

    return orders


def build_data(customers: dict, orders: list[dict]) -> dict:
    result = {
        str(customer_id): {"orders_quantity": 0, "orders_completed": 0}
        for customer_id in customers
    }

    for order in orders:
        customer_id = order["customer_id"]
        if customer_id not in customers:
            raise ValueError(
                f"Order {order['order_id']} links unknown customer {customer_id}"
            )

        key = str(customer_id)
        result[key]["orders_quantity"] += 1
        if order["status"] == "completed":
            result[key]["orders_completed"] += 1

    return result


if __name__ == "__main__":
    customers = load_customers("second/customers.json")
    orders = load_orders("second/orders.csv")
    data = build_data(customers, orders)

    with open("second/data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

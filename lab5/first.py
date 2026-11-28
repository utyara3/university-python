import csv
import json
import os
from typing import TextIO

FIELDNAMES = ["id", "name", "age", "position", "salary", "remote"]


def _parse_bool(value: str) -> bool:
    value = value.lower()

    if value == "true":
        return True
    if value == "false":
        return False

    raise ValueError(f"Value '{value!r}' must be 'true' or 'false'")


def read_csv(
    csv_stream: TextIO, fieldnames: list[str]
) -> list[dict[str, str | int | bool]]:
    reader = csv.DictReader(csv_stream)
    if reader.fieldnames != fieldnames:
        raise ValueError(f"Неверные заголовки: {reader.fieldnames}")

    records = []
    for i, row in enumerate(reader, start=2):
        try:
            record = {
                "id": int(row["id"]),
                "name": row["name"],
                "age": int(row["age"]),
                "job": {
                    "position": row["position"],
                    "salary": int(row["salary"]),
                },
                "remote": _parse_bool(row["remote"]),
            }
        except (KeyError, ValueError) as e:
            raise ValueError(f"Строка {i}: {e}") from e
        records.append(record)

    return records


def write_csv(csv_stream: TextIO, data: list, fieldnames: list[str]) -> None:
    writer = csv.DictWriter(csv_stream, fieldnames=FIELDNAMES)
    writer.writeheader()
    for item in data:
        try:
            writer.writerow(
                {
                    "id": item["id"],
                    "name": item["name"],
                    "age": item["age"],
                    "position": item["job"]["position"],
                    "salary": item["job"]["salary"],
                    "remote": "true" if item["remote"] else "false",
                }
            )
        except (KeyError, TypeError) as e:
            raise ValueError(f"Invalid record: {item!r}") from e


def csv_to_json(csv_path: str, json_path: str) -> None:
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"File '{csv_path}' not found")

    with open(csv_path, "r", encoding="utf-8", newline="") as f:
        records = read_csv(f, FIELDNAMES)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(records, f, indent=4, ensure_ascii=False)


def json_to_csv(json_path: str, csv_path: str) -> None:
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise TypeError("JSON must contain list of objects")

    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        write_csv(f, data, FIELDNAMES)


def compare_csv(path1: str, path2: str) -> bool:
    def read_all(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            return list(csv.reader(f))

    return read_all(path1) == read_all(path2)


if __name__ == "__main__":
    csv_to_json("first/employees.csv", "first/employees.json")
    json_to_csv("first/employees.json", "first/employees_restored.csv")
    print(
        f"Match: {compare_csv('first/employees.csv', 'first/employees_restored.csv')}"
    )

"""Small, Spark-free model of order batch deduplication and idempotent upserts.

This intentionally does not emulate a Delta transaction log or ACID guarantees.
"""
from __future__ import annotations
import csv
from pathlib import Path
from decimal import Decimal

FIELDS = ("order_id", "customer_id", "order_date", "amount", "status", "updated_at")
DATA = Path(__file__).resolve().parents[1] / "data"

def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for index, row in enumerate(rows, 1):
        missing = set(FIELDS) - set(row)
        if missing or any(not row.get(field) for field in FIELDS):
            raise ValueError(f"Invalid row {index}: {missing or 'empty mandatory field'}")
        Decimal(row["amount"])
    return rows

def latest_per_order(rows: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    """Choose latest updated_at; for exact timestamp conflicts reject divergent data."""
    result: dict[str, dict[str, str]] = {}
    for row in rows:
        key = row["order_id"]
        old = result.get(key)
        if old is None or row["updated_at"] > old["updated_at"]:
            result[key] = row.copy()
        elif row["updated_at"] == old["updated_at"] and row != old:
            raise ValueError(f"Conflicting rows at same version for order {key}")
    return result

def apply_batch(current: dict[str, dict[str, str]], batch: list[dict[str, str]]) -> dict[str, dict[str, str]]:
    """Keep newest order state; ignore stale data and unchanged exact replays."""
    destination = {key: value.copy() for key, value in current.items()}
    for key, incoming in latest_per_order(batch).items():
        existing = destination.get(key)
        if existing is None or incoming["updated_at"] > existing["updated_at"]:
            destination[key] = incoming.copy()
        elif incoming["updated_at"] == existing["updated_at"] and incoming != existing:
            raise ValueError(f"Conflicting replay for order {key}")
    return destination

def metrics(current: dict[str, dict[str, str]]) -> dict[str, str | int]:
    active = [r for r in current.values() if r["status"] != "CANCELLED"]
    return {"current_orders": len(current), "active_orders": len(active), "active_amount": str(sum((Decimal(r["amount"]) for r in active), Decimal("0.00")))}

def main() -> None:
    initial = load_rows(DATA / "orders_initial.csv")
    changes = load_rows(DATA / "orders_changes.csv")
    baseline = apply_batch({}, initial)
    latest = apply_batch(baseline, changes)
    replay = apply_batch(latest, changes)
    assert latest == replay
    print("Initial:", metrics(baseline))
    print("After changes:", metrics(latest))
    print("Repeated batch yields same result:", latest == replay)

if __name__ == "__main__":
    main()

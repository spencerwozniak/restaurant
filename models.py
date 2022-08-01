#!/usr/bin/env python3
"""Data models for the restaurant simulator."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


class EmployeeRole(Enum):
    SERVER = "server"
    HOST = "host"
    CHEF = "chef"
    MANAGER = "manager"


class OrderStatus(Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    READY = "ready"
    SERVED = "served"
    PAID = "paid"


@dataclass
class MenuItem:
    name: str
    price: float
    category: str = "entree"
    prep_time: int = 10  # minutes

    def __str__(self) -> str:
        return f"{self.name} - ${self.price:.2f}"


@dataclass
class Employee:
    name: str
    role: EmployeeRole
    employee_id: int = field(default_factory=lambda: id(object()))

    def __str__(self) -> str:
        return f"{self.name} ({self.role.value})"


@dataclass
class Party:
    size: int
    name: str = "Guest"
    arrival_time: datetime = field(default_factory=datetime.now)

    def __len__(self) -> int:
        return self.size

    def __str__(self) -> str:
        return f"Party of {self.size} ({self.name})"


@dataclass
class Table:
    number: int
    capacity: int
    server: Optional[Employee] = None
    party: Optional[Party] = None

    @property
    def is_available(self) -> bool:
        return self.party is None

    def seat_party(self, party: Party) -> bool:
        if self.is_available and party.size <= self.capacity:
            self.party = party
            return True
        return False

    def clear(self) -> None:
        self.party = None

    def __str__(self) -> str:
        status = "Available" if self.is_available else f"Occupied ({self.party})"
        return f"Table {self.number} (seats {self.capacity}): {status}"


@dataclass
class Order:
    table: Table
    items: list[MenuItem] = field(default_factory=list)
    status: OrderStatus = OrderStatus.PENDING
    order_id: int = field(default_factory=lambda: id(object()))
    created_at: datetime = field(default_factory=datetime.now)

    def add_item(self, item: MenuItem) -> None:
        self.items.append(item)

    def remove_item(self, item_name: str) -> bool:
        for i, item in enumerate(self.items):
            if item.name.lower() == item_name.lower():
                self.items.pop(i)
                return True
        return False

    @property
    def total(self) -> float:
        return sum(item.price for item in self.items)

    def __str__(self) -> str:
        items_str = ", ".join(item.name for item in self.items) or "No items"
        return f"Order #{self.order_id % 1000:03d} (Table {self.table.number}): {items_str} - ${self.total:.2f} [{self.status.value}]"


class Menu:
    def __init__(self, name: str = "Main Menu"):
        self.name = name
        self.items: list[MenuItem] = []

    def add_item(self, item: MenuItem) -> None:
        self.items.append(item)

    def remove_item(self, item_name: str) -> bool:
        for i, item in enumerate(self.items):
            if item.name.lower() == item_name.lower():
                self.items.pop(i)
                return True
        return False

    def get_item(self, item_name: str) -> Optional[MenuItem]:
        for item in self.items:
            if item.name.lower() == item_name.lower():
                return item
        return None

    def get_by_category(self, category: str) -> list[MenuItem]:
        return [item for item in self.items if item.category.lower() == category.lower()]

    def __str__(self) -> str:
        lines = [f"=== {self.name} ==="]
        categories = sorted(set(item.category for item in self.items))
        for category in categories:
            lines.append(f"\n{category.upper()}")
            for item in self.get_by_category(category):
                lines.append(f"  {item}")
        return "\n".join(lines)

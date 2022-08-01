#!/usr/bin/env python3
"""Restaurant simulator core logic."""

from __future__ import annotations

from models import (
    Employee,
    EmployeeRole,
    Menu,
    MenuItem,
    Order,
    OrderStatus,
    Party,
    Table,
)


class Restaurant:
    """Main restaurant simulator class that manages all operations."""

    def __init__(self, name: str = "The Python Bistro"):
        self.name = name
        self.tables: list[Table] = []
        self.employees: list[Employee] = []
        self.menu = Menu()
        self.orders: list[Order] = []
        self.waiting_list: list[Party] = []
        self._setup_default_data()

    def _setup_default_data(self) -> None:
        """Initialize restaurant with default tables, staff, and menu."""
        # Create tables
        for i in range(1, 6):
            capacity = 2 if i <= 2 else 4 if i <= 4 else 6
            self.tables.append(Table(number=i, capacity=capacity))

        # Create staff
        self.employees = [
            Employee("Alice", EmployeeRole.HOST),
            Employee("Bob", EmployeeRole.SERVER),
            Employee("Carol", EmployeeRole.SERVER),
            Employee("Dan", EmployeeRole.CHEF),
        ]

        # Assign servers to tables
        servers = [e for e in self.employees if e.role == EmployeeRole.SERVER]
        for i, table in enumerate(self.tables):
            table.server = servers[i % len(servers)]

        # Create menu
        menu_items = [
            MenuItem("Caesar Salad", 12.99, "appetizer", 5),
            MenuItem("Soup of the Day", 8.99, "appetizer", 5),
            MenuItem("Garlic Bread", 6.99, "appetizer", 5),
            MenuItem("Grilled Salmon", 24.99, "entree", 15),
            MenuItem("Ribeye Steak", 32.99, "entree", 20),
            MenuItem("Pasta Primavera", 18.99, "entree", 12),
            MenuItem("Chicken Parmesan", 21.99, "entree", 15),
            MenuItem("Veggie Burger", 15.99, "entree", 10),
            MenuItem("Chocolate Cake", 9.99, "dessert", 3),
            MenuItem("Cheesecake", 8.99, "dessert", 3),
            MenuItem("Ice Cream", 5.99, "dessert", 2),
            MenuItem("Coffee", 3.99, "beverage", 2),
            MenuItem("Iced Tea", 2.99, "beverage", 1),
            MenuItem("Soda", 2.49, "beverage", 1),
        ]
        for item in menu_items:
            self.menu.add_item(item)

    # Table Management
    def get_available_tables(self, party_size: int = 1) -> list[Table]:
        """Get tables that can accommodate the given party size."""
        return [t for t in self.tables if t.is_available and t.capacity >= party_size]

    def seat_party(self, party: Party, table_number: int | None = None) -> Table | None:
        """Seat a party at a specific table or the best available one."""
        if table_number:
            for table in self.tables:
                if table.number == table_number and table.seat_party(party):
                    return table
            return None

        available = self.get_available_tables(party.size)
        if available:
            # Seat at smallest available table that fits
            available.sort(key=lambda t: t.capacity)
            table = available[0]
            table.seat_party(party)
            return table

        # No table available, add to waiting list
        self.waiting_list.append(party)
        return None

    def clear_table(self, table_number: int) -> bool:
        """Clear a table and check waiting list."""
        for table in self.tables:
            if table.number == table_number:
                table.clear()
                self._check_waiting_list()
                return True
        return False

    def _check_waiting_list(self) -> None:
        """Try to seat waiting parties."""
        for party in self.waiting_list[:]:
            if self.seat_party(party):
                self.waiting_list.remove(party)

    # Order Management
    def create_order(self, table_number: int) -> Order | None:
        """Create a new order for a table."""
        for table in self.tables:
            if table.number == table_number and not table.is_available:
                order = Order(table=table)
                self.orders.append(order)
                return order
        return None

    def get_table_orders(self, table_number: int) -> list[Order]:
        """Get all orders for a table."""
        return [o for o in self.orders if o.table.number == table_number]

    def get_active_orders(self) -> list[Order]:
        """Get all unpaid orders."""
        return [o for o in self.orders if o.status != OrderStatus.PAID]

    def update_order_status(self, order: Order, status: OrderStatus) -> None:
        """Update an order's status."""
        order.status = status

    # Staff Management
    def get_employees_by_role(self, role: EmployeeRole) -> list[Employee]:
        """Get all employees with a specific role."""
        return [e for e in self.employees if e.role == role]

    # Statistics
    def get_stats(self) -> dict:
        """Get current restaurant statistics."""
        occupied = sum(1 for t in self.tables if not t.is_available)
        active_orders = len(self.get_active_orders())
        total_revenue = sum(o.total for o in self.orders if o.status == OrderStatus.PAID)

        return {
            "tables_occupied": occupied,
            "tables_total": len(self.tables),
            "waiting_parties": len(self.waiting_list),
            "active_orders": active_orders,
            "total_orders": len(self.orders),
            "revenue": total_revenue,
        }

    def __str__(self) -> str:
        stats = self.get_stats()
        return (
            f"=== {self.name} ===\n"
            f"Tables: {stats['tables_occupied']}/{stats['tables_total']} occupied\n"
            f"Waiting: {stats['waiting_parties']} parties\n"
            f"Active Orders: {stats['active_orders']}\n"
            f"Revenue: ${stats['revenue']:.2f}"
        )

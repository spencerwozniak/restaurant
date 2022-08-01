#!/usr/bin/env python3
"""CLI interface for the restaurant simulator."""

from __future__ import annotations

import sys
from simulator import Restaurant
from models import Party, OrderStatus


class RestaurantCLI:
    """Command-line interface for the restaurant simulator."""

    def __init__(self):
        self.restaurant = Restaurant()
        self.running = True
        self.current_order = None

    def clear_screen(self) -> None:
        print("\033[2J\033[H", end="")

    def print_header(self, title: str) -> None:
        print(f"\n{'=' * 40}")
        print(f"  {title}")
        print(f"{'=' * 40}\n")

    def print_menu(self) -> None:
        self.print_header(self.restaurant.name)
        print("1. View Tables")
        print("2. Seat Party")
        print("3. View Menu")
        print("4. Take Order")
        print("5. View Orders")
        print("6. Update Order Status")
        print("7. Process Payment")
        print("8. Clear Table")
        print("9. View Stats")
        print("0. Exit")
        print()

    def get_input(self, prompt: str) -> str:
        try:
            return input(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return ""

    def get_int(self, prompt: str, default: int | None = None) -> int | None:
        val = self.get_input(prompt)
        if not val and default is not None:
            return default
        try:
            return int(val)
        except ValueError:
            print("Please enter a valid number.")
            return None

    def view_tables(self) -> None:
        self.print_header("Tables")
        for table in self.restaurant.tables:
            print(table)
        if self.restaurant.waiting_list:
            print(f"\nWaiting List: {len(self.restaurant.waiting_list)} parties")
            for party in self.restaurant.waiting_list:
                print(f"  - {party}")

    def seat_party(self) -> None:
        self.print_header("Seat Party")
        name = self.get_input("Party name: ") or "Guest"
        size = self.get_int("Party size: ")
        if not size or size < 1:
            print("Invalid party size.")
            return

        party = Party(size=size, name=name)
        available = self.restaurant.get_available_tables(size)

        if not available:
            self.restaurant.waiting_list.append(party)
            print(f"No tables available. {party} added to waiting list.")
            return

        print("\nAvailable tables:")
        for table in available:
            print(f"  {table}")

        table_num = self.get_int("\nTable number (or Enter for auto): ")
        table = self.restaurant.seat_party(party, table_num)

        if table:
            print(f"\n{party} seated at Table {table.number}")
        else:
            print("Could not seat party at that table.")

    def view_menu(self) -> None:
        self.print_header("Menu")
        print(self.restaurant.menu)

    def take_order(self) -> None:
        self.print_header("Take Order")

        # Show occupied tables
        occupied = [t for t in self.restaurant.tables if not t.is_available]
        if not occupied:
            print("No occupied tables.")
            return

        print("Occupied tables:")
        for table in occupied:
            print(f"  Table {table.number}: {table.party}")

        table_num = self.get_int("\nTable number: ")
        if not table_num:
            return

        order = self.restaurant.create_order(table_num)
        if not order:
            print("Invalid table or table is empty.")
            return

        print(f"\nCreated order for Table {table_num}")
        print("Enter menu items (empty line to finish):\n")

        while True:
            item_name = self.get_input("Add item: ")
            if not item_name:
                break

            menu_item = self.restaurant.menu.get_item(item_name)
            if menu_item:
                order.add_item(menu_item)
                print(f"  Added: {menu_item}")
            else:
                print(f"  '{item_name}' not found on menu.")

        if order.items:
            print(f"\nOrder complete: {order}")
        else:
            print("\nNo items added. Order cancelled.")
            self.restaurant.orders.remove(order)

    def view_orders(self) -> None:
        self.print_header("Orders")
        orders = self.restaurant.get_active_orders()
        if not orders:
            print("No active orders.")
            return

        for order in orders:
            print(order)
            for item in order.items:
                print(f"    - {item}")

    def update_order_status(self) -> None:
        self.print_header("Update Order Status")
        orders = self.restaurant.get_active_orders()
        if not orders:
            print("No active orders.")
            return

        print("Active orders:")
        for i, order in enumerate(orders, 1):
            print(f"  {i}. {order}")

        choice = self.get_int("\nSelect order number: ")
        if not choice or choice < 1 or choice > len(orders):
            print("Invalid selection.")
            return

        order = orders[choice - 1]
        print(f"\nCurrent status: {order.status.value}")
        print("\nNew status:")
        print("  1. Pending")
        print("  2. Preparing")
        print("  3. Ready")
        print("  4. Served")

        status_choice = self.get_int("Select: ")
        status_map = {
            1: OrderStatus.PENDING,
            2: OrderStatus.PREPARING,
            3: OrderStatus.READY,
            4: OrderStatus.SERVED,
        }

        if status_choice in status_map:
            order.status = status_map[status_choice]
            print(f"Order updated to: {order.status.value}")
        else:
            print("Invalid status.")

    def process_payment(self) -> None:
        self.print_header("Process Payment")
        orders = [o for o in self.restaurant.orders if o.status == OrderStatus.SERVED]
        if not orders:
            print("No orders ready for payment (must be served first).")
            return

        print("Orders ready for payment:")
        for i, order in enumerate(orders, 1):
            print(f"  {i}. Table {order.table.number}: ${order.total:.2f}")

        choice = self.get_int("\nSelect order: ")
        if not choice or choice < 1 or choice > len(orders):
            print("Invalid selection.")
            return

        order = orders[choice - 1]
        print(f"\nTotal: ${order.total:.2f}")

        tip_pct = self.get_int("Tip percentage (default 20): ", 20)
        tip = order.total * (tip_pct / 100)
        total_with_tip = order.total + tip

        print(f"Tip: ${tip:.2f}")
        print(f"Grand Total: ${total_with_tip:.2f}")

        confirm = self.get_input("\nProcess payment? (y/n): ")
        if confirm.lower() == "y":
            order.status = OrderStatus.PAID
            print("Payment processed!")

    def clear_table(self) -> None:
        self.print_header("Clear Table")
        occupied = [t for t in self.restaurant.tables if not t.is_available]
        if not occupied:
            print("No occupied tables.")
            return

        print("Occupied tables:")
        for table in occupied:
            print(f"  {table}")

        table_num = self.get_int("\nTable to clear: ")
        if table_num and self.restaurant.clear_table(table_num):
            print(f"Table {table_num} cleared.")
        else:
            print("Could not clear table.")

    def view_stats(self) -> None:
        self.print_header("Statistics")
        print(self.restaurant)

    def run(self) -> None:
        """Main CLI loop."""
        self.clear_screen()
        print(f"\nWelcome to {self.restaurant.name} Simulator!")

        while self.running:
            self.print_menu()
            choice = self.get_input("Select option: ")

            actions = {
                "1": self.view_tables,
                "2": self.seat_party,
                "3": self.view_menu,
                "4": self.take_order,
                "5": self.view_orders,
                "6": self.update_order_status,
                "7": self.process_payment,
                "8": self.clear_table,
                "9": self.view_stats,
                "0": self.exit_app,
            }

            if choice in actions:
                actions[choice]()
                if choice != "0":
                    self.get_input("\nPress Enter to continue...")
            else:
                print("Invalid option.")

    def exit_app(self) -> None:
        print("\nThank you for using the Restaurant Simulator!")
        self.running = False


def main():
    cli = RestaurantCLI()
    cli.run()


if __name__ == "__main__":
    main()

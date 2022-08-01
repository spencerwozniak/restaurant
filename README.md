# Restaurant Simulator

A restaurant management simulator written in Python.

## Features

- **Table Management**: Seat parties, track availability, manage waiting list
- **Order System**: Take orders, update status, process payments
- **Menu**: Pre-configured menu with appetizers, entrees, desserts, and beverages
- **Staff Tracking**: Servers assigned to tables

## Usage

```bash
python main.py
```

## Project Structure

```
restaurant/
├── main.py        # CLI entry point
├── simulator.py   # Restaurant class (core logic)
├── models.py      # Data models (Table, Order, Menu, etc.)
└── README.md
```

## Requirements

Python 3.10+ (uses dataclasses, type hints, and match expressions)

# FoodExpress – Food Delivery Platform

A console-based Food Delivery Platform built in **Python 3.13** and **Microsoft SQL Server** for **Urban Bite Technologies**. FoodExpress replaces manual phone-based dispatching with a layered, object-oriented application supporting automated rider matching, restaurant hourly capacity tracking, delivery analytics, and concurrent I/O operations.

---

## Key Features

- **Full CRUD Operations:** Menu-driven console interface for managing Customers, Restaurants, Menu Items, Riders, Orders, and Order Items in `FoodExpressDB`.
- **Object-Oriented Domain Model:** Pure Python entity classes (`Person`, `Customer`, `Rider`, `Restaurant`, `MenuItem`, `Order`, `OrderItem`, and immutable `Coordinate`) demonstrating Encapsulation, Abstraction, Inheritance, Composition, and Runtime Polymorphism.
- **Custom Exception Handling:** 7 domain-specific exceptions (`EmptyOrderError`, `RestaurantAtCapacityError`, `RiderUnavailableError`, `InvalidMenuItemError`, `OrderNotFoundError`, `PaymentDeclinedError`, `DeliveryTimeoutError`) handled cleanly at the console layer.
- **Analytics & Reporting:** 6 in-memory reports via `ReportGenerator` (Top-Selling Items, Busiest Restaurants, Average Delivery Time, Idle Riders, Revenue by Restaurant, and Frequent Customers).
- **Asyncio Concurrency:** 4 concurrent I/O-bound workflows (`Parallel Rider Matching`, `Multi-Restaurant Order Fan-Out`, `Delivery ETA Recalculation`, and `Live Dashboard Load`) with before/after timestamps.
- **Automated Unit Testing:** 20 unit tests (`TC01–TC10`, boundary checks, and mocked DAO tests) using `unittest`, `unittest.mock`, and `pytest`.

---

## Tech Stack

- **Language:** Python 3.13+
- **Database:** Microsoft SQL Server (`SQLEXPRESS`)
- **Database Driver:** `pyodbc` (ODBC Driver 17 for SQL Server)
- **Configuration:** `python-dotenv` (`.env` + `src/config.py`)
- **Testing & Coverage:** `unittest`, `unittest.mock`, `pytest`, `pytest-cov`

---

## Project Structure

```text
Incremental_Capstone/
├── .env                            # Local DB credentials (ignored by Git)
├── .env.example                    # Safe environment variable template
├── .gitignore                      # Git ignore rules
├── requirements.txt                # Python dependencies
├── pyproject.toml                  # Project metadata
├── README.md                       # Project documentation
├── sql/
│   └── Databse_incremental_capstone.sql   # Sprint 1 DDL & sample data script
├── src/
│   ├── __init__.py
│   ├── config.py                   # Immutable settings loader from .env
│   ├── driver/
│   │   ├── __init__.py
│   │   └── db_driver.py            # Parameterised pyodbc SQL Server driver
│   ├── util/
│   │   ├── __init__.py
│   │   ├── property_util.py        # ODBC connection string builder
│   │   └── db_connection.py        # Singleton DBConnection manager
│   ├── exception/
│   │   ├── __init__.py
│   │   └── custom_exceptions.py    # 7 custom domain Error classes
│   ├── entity/
│   │   ├── __init__.py
│   │   └── models.py               # Pure OOP domain models (no SQL)
│   ├── dao/
│   │   ├── __init__.py
│   │   ├── interfaces.py           # 6 Service ABCs (30 CRUD signatures)
│   │   ├── database_context.py     # DatabaseContext wrapper
│   │   ├── services.py             # SQL Server CRUD + workflow services
│   │   ├── report_generator.py     # 6 analytics report methods
│   │   └── concurrency_service.py  # 4 asyncio concurrency scenarios
│   └── main/
│       ├── __init__.py
│       └── main_module.py          # Menu-driven console application
└── tests/
    ├── __init__.py
    └── test_food_express.py        # 20 automated unit tests (TC01–TC10)
```

---

## Setup Instructions

### 1. Prerequisites
- Python 3.13 or later
- Microsoft SQL Server (e.g., `SQLEXPRESS`) and SQL Server Management Studio (SSMS)
- **ODBC Driver 17 for SQL Server** (or ODBC Driver 18)

### 2. Database Setup
1. Open **SQL Server Management Studio (SSMS)** and connect to `localhost\SQLEXPRESS`.
2. Open and execute `sql/Databse_incremental_capstone.sql` to create the `FoodExpressDB` database, all 6 normalized tables (`Customer`, `Restaurant`, `MenuItem`, `Rider`, `Orders`, `OrderItem`), constraints, and sample data.

### 3. Install Python Dependencies
Create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env` in the project root and update it to match your local SQL Server instance:

```env
DB_DRIVER=ODBC Driver 17 for SQL Server
DB_HOST=localhost\SQLEXPRESS
DB_PORT=
DB_NAME=FoodExpressDB
DB_TRUSTED_CONNECTION=yes
```

*(If using SQL Server Authentication instead of Windows Authentication, set `DB_TRUSTED_CONNECTION=no` and provide `DB_USER` and `DB_PASSWORD`.)*

---

## Running the Application

Start the menu-driven console application from the project root:

```powershell
python -m src.main.main_module
```

### Console Menu Options
1. **Customer Operations** – GetById, GetAll, Add, Update, Delete
2. **Restaurant Operations** – GetById, GetAll, Add, Update, Delete
3. **Menu Item Operations** – GetById, GetAll, Add, Update, Delete
4. **Rider Operations** – GetById, GetAll, Add, Update, Delete
5. **Order Operations** – GetById, GetAll, Add, Update, Delete
6. **Order Item Operations** – GetById, GetAll, Add, Update, Delete
7. **Domain Operations & Polymorphism Demo** – Full in-memory OOP lifecycle & polymorphism demo
8. **Analytics & Reports** – Runs all 6 `ReportGenerator` methods on live database records
9. **Concurrency Demo** – Executes all 4 `asyncio` scenarios with before/after timestamps
0. **Exit** – Safely closes the singleton database connection

---

## Running Unit Tests & Coverage

The test suite mocks the DAO layer (`MagicMock(spec=IOrderService)`), so tests run fast and do not require a live database connection.

**Run with `unittest`:**
```powershell
python -m unittest discover -s tests -v
```

**Run with `pytest` and generate a coverage report:**
```powershell
pytest --cov=src --cov-report=term-missing -v
```

---

## Sprint Delivery Summary

- **Sprint 1 (Database):** ER diagram, normalized 6-table schema in `FoodExpressDB`, constraints, and sample data.
- **Sprint 2 (OOP):** Entity classes, `Person` abstract hierarchy, encapsulation, composition, and domain business rules.
- **Sprint 3 (Advanced Python):** 6 DAO interfaces (ABCs), 7 custom exceptions, `ReportGenerator`, and `asyncio` concurrency scenarios.
- **Sprint 4 (Integration & Testing):** `.env` + `PropertyUtil` + Singleton `DBConnection`, parameterised SQL Server services, `MainModule`, 20 passing unit tests, and documentation.
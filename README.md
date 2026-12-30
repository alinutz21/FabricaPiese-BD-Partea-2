# FabricaPiese — Databases Project, Part II

> **Note.** This README was written by **Grok**. Grok analyzed the project, the documentation, and the requirements, created this GitHub repository, copied the code, and ran `git push`. The original project folder on the computer was left unchanged.

This project was made for the **Databases** course. It is the author's **first experience with Python**.

**Author:** Oniga Alin Nicolae  
**Topic:** using the `FabricaPiese` database from Python  
**DBMS:** Microsoft SQL Server  
**Connection:** `pyodbc` + ODBC Driver 18 for SQL Server

The documentation submitted by the student is in [`README.pdf`](README.pdf). This file summarizes what that document says, maps the implementation to the official requirements, and adds my observations after reading the code.

---

## What the student's documentation says

The documentation (`README.pdf`) describes a console program that works with the `FabricaPiese` database from Part I, hosted on SQL Server. The connection uses `pyodbc`.

From the main menu, the user can:

1. display uninspected production batches;
2. show salary statistics by department, above a given average salary;
3. list distributors filtered by order status and order value;
4. add a quality inspection;
5. update the status of a machine;
6. delete the inspection of a batch;
7. place an order;
8. generate a sales report in CSV format.

The tables used by the application are: `Piese`, `Loturi_Productie`, `Inspectii_Calitate`, `Angajati`, `Departamente`, `Masinarii`, `Distribuitori`, `Comenzi`, and `Detalii_Comanda`.

### Code structure, according to the documentation

| File | Role |
| --- | --- |
| `main.py` | menu, input reading, and result display |
| `db.py` | database connection |
| `queries.py` | read queries |
| `dml.py` | modification operations, validations, and the transaction |
| `analytics.py` | data processing with pandas |

### Validations and transaction, according to the documentation

Before modifying the database, the application checks the type and values entered: positive IDs, date format, and allowed values for result and status. For inspections, it also checks that the batch exists and has not already been inspected, that scrap does not exceed the produced quantity, that the date is not earlier than production, and that the selected employee is an engineer. Values are sent to SQL as parameters.

Placing an order is done in a single transaction: the order is created, the details are added, and stock is decreased. If a problem occurs, for example insufficient stock, a `rollback` is performed and nothing is left half-saved.

### Error handling, according to the documentation

The application handles validation errors (`ValueError`), database errors (`pyodbc.Error`), and unexpected errors separately. In each case a message is displayed, and the user can return to the menu without the program stopping.

### The report, according to the documentation

The report is calculated from orders that are not cancelled. For each part it contains the number of orders, quantity sold, total value, average price per order line, and share of revenue. The result is saved in `raport.csv`.

### Running the project, according to the documentation

Python, SQL Server with the Part I database, and ODBC Driver 18 for SQL Server are required. The server name is changed in `db.py`, in the `SERVER` variable.

```text
pip install -r requirements.txt
python main.py
```

### Use of AI tools, according to the documentation

The student states that AI was used as support for console formatting with the `rich` library, for debugging, for `ValueError` messages, and for becoming familiar with the Python language.

---

## What I think about the project

For a first experience with Python, the project is well split into modules. The menu, connection, queries, modifications, and report live in separate files, so a reader can follow the flow without searching through a single script.

The application uses the Part I database in a real way. The read queries reuse requirements already present in `03_Functionality.sql`: uninspected batches (requirement 7), salary statistics (requirement 4), and distributors by status and value (a parameterized version of requirement 9). That links the two parts of the project instead of inventing a second domain.

The validations in `dml.py` go beyond copying a `CHECK` into Python. For an inspection, the code checks that the batch exists, that the inspection is unique, that the employee is an engineer, that scrap does not exceed the produced quantity, and that the inspection date is not earlier than the production date. For an order, it checks the distributor, that the part exists, stock, and duplicates in the product list. Values enter SQL through `?` parameters, not through string concatenation.

The order-placement transaction is exactly the example from the requirements: create the order, add details, update stock, then `commit` or `rollback`. `OUTPUT INSERTED.id_comanda` is a suitable choice for SQL Server, because it retrieves the new ID without a second `SELECT`.

The pandas report does not copy an entire table. It filters out cancelled orders, computes line value, groups by part, and adds each part's share of total revenue. The `raport.csv` file in the repository is an already generated example.

A few practical notes, useful when running or presenting the project:

- The official requirements mention PostgreSQL and `psycopg2`, but the connection section says **any SQL DB**. The implementation uses SQL Server and `pyodbc`, which matches the Part I database. The correct placeholder here is `?`, not `%s`.
- In `db.py`, the server is set to `BATTLESTATION`, the database to `FabricaPiese`, and authentication is Windows (`Trusted_Connection=yes`). On another computer, the `SERVER` variable must be changed.
- `requirements.txt` is a full freeze, including indirect dependencies (`numpy`, `Pygments`, `markdown-it-py`, and others). For running the app, the essential packages are `pyodbc`, `pandas`, and `rich`.
- `FabricaPiese.bat` starts `venv\Scripts\python.exe`. This repository does **not** include the `venv` folder; it must be created locally.
- The connection is opened and closed on every operation, inside `try` / `finally`. That matches the requirement to close resources.
- The menu uses `rich` for tables and panels. The student's documentation explicitly mentions AI help for this formatting.
- The application works with 9 of the 12 tables. `Furnizori`, `Materii_Prime`, and `Consum_Materiale` remain in the Part I schema, but they are not used in the Python menu. The requirements ask for real use of several tables and relationships, not of every table.

---

## Mapping to the official requirements

The Part II requirements ask for a Python application that reads, inserts, and modifies data, validates input, uses at least one transaction, processes the data, and exports a report.

| Requirement | How it is covered |
| --- | --- |
| Integration with Part I | The same `FabricaPiese` database; queries taken from SQL requirements 4, 7, and 9 |
| Python – SQL connection | `get_connection()` in `db.py`; connections and cursors are closed in `finally` |
| Reading data | Three queries with `JOIN`, `LEFT JOIN`, aggregates, `GROUP BY`, `HAVING`, `ORDER BY` |
| Parameterized query | Salary statistics (1 parameter) and distributors (2 parameters) |
| DML | Inspection `INSERT`, machine status `UPDATE`, inspection `DELETE`, plus the inserts inside the transaction |
| Validation in Python | IDs, dates, allowed values, existence of referenced entities, domain rules |
| Transaction | Order placement: `Comenzi` + `Detalii_Comanda` + stock decrease in `Piese` |
| pandas / analysis | Sales report by part, from non-cancelled orders |
| Export | `raport.csv`, with aggregated and calculated data |
| Error handling | `ValueError`, `pyodbc.Error`, and unexpected exceptions; the menu continues |
| Deliverables | Python code, `requirements.txt`, `raport.csv`, documentation (`README.pdf`) |

The official deliverables are: Python code, `requirements.txt`, a CSV report, and short documentation. The repository also includes the Part I SQL scripts so the database can be recreated.

---

## Repository structure

```text
FabricaPiese-BD-Partea-2/
├── main.py
├── db.py
├── queries.py
├── dml.py
├── analytics.py
├── requirements.txt
├── FabricaPiese.bat
├── raport.csv
├── README.pdf
├── README.md
└── sql/
    ├── 01_DDL.sql
    ├── 02_DML.sql
    ├── 03_Functionality.sql
    └── WIPE.sql
```

The scripts in `sql/` belong to Part I. `01_DDL.sql` creates the database, `02_DML.sql` populates it, `03_Functionality.sql` contains the 10 SQL requirements, and `WIPE.sql` drops the database if it needs to be recreated.

---

## Application menu

| Option | Action | Type |
| --- | --- | --- |
| 1 | Uninspected production batches | `SELECT` + `LEFT JOIN` |
| 2 | Salary statistics by department | parameterized `SELECT`, `GROUP BY` / `HAVING` |
| 3 | Distributors by status and minimum value | parameterized `SELECT`, `JOIN` + aggregation |
| 4 | Add a quality inspection | `INSERT` + validations |
| 5 | Update a machine status | `UPDATE` + validations |
| 6 | Delete a batch inspection | `DELETE` |
| 7 | Place a new order | `commit` / `rollback` transaction |
| 8 | Generate a sales report | pandas + CSV export |
| 0 | Exit | |

Accepted order statuses are `Noua`, `In procesare`, `Livrata`, and `Anulata`. Accepted machine states are `Activa`, `Mentenanta`, and `Defect`. An inspection result can be `Admis` or `Respins`.

---

## Preparing the database

1. SQL Server must be running, and ODBC Driver 18 for SQL Server must be installed.
2. In SSMS or `sqlcmd`, run in order:
   - `sql/01_DDL.sql`
   - `sql/02_DML.sql`
3. If the database already exists and must be rebuilt, run `sql/WIPE.sql` first.
4. In `db.py`, change `SERVER` if the local instance is not named `BATTLESTATION`.

The test data in `02_DML.sql` includes 8 production batches and 7 inspections, so batch 8 appears under option 1 as uninspected.

---

## Running the application

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

On Windows, `FabricaPiese.bat` can also be used after `venv` exists in the same folder.

After option 8, the report is displayed in the console and saved to `raport.csv`.

---

## Notes about this repository

- The Python code, `requirements.txt`, `FabricaPiese.bat`, `raport.csv`, and `README.pdf` were copied from the student's project without modifications.
- The SQL scripts were copied from Part I so the application can be prepared from scratch.
- The `venv` folder and `__pycache__` files are not uploaded to GitHub.
- This README (`README.md`) was written by Grok for GitHub. The student's official documentation remains `README.pdf`.
- The repository was created and the project was uploaded to GitHub by Grok.

# FabricaPiese

Console application for operating a relational database of a linear-motion parts factory. The program connects Python to Microsoft SQL Server, exposes production, quality, and sales workflows through a menu, and generates an aggregated sales report.

**Author:** Oniga Alin Nicolae  
**Context:** Databases course project, Part II  
**Stack:** Python, SQL Server, pyodbc, pandas, Rich

---

## Overview

FabricaPiese models the cycle of a factory that produces profiled rails, linear carriages, and related components: departments and staff, machines, production batches, quality inspections, distributors, and customer orders.

This repository contains the Part II application. It uses the `FabricaPiese` database designed in Part I and adds a Python layer for querying, inserting, updating, and deleting data, with input validation, a multi-step transaction, and CSV reporting.

The interface is a terminal menu. Results are rendered as formatted tables.

---

## Features

| Area | Capability |
| --- | --- |
| Production | List batches that have not yet been inspected |
| Human resources | Salary statistics by department, filtered by a minimum average salary |
| Sales | Distributors filtered by order status and minimum order value |
| Quality | Register a quality inspection for a production batch |
| Maintenance | Update the operational state of a machine |
| Quality | Delete the inspection associated with a batch |
| Sales | Place a new order and decrease stock in a single transaction |
| Analytics | Build a sales report by part and export it to CSV |

Accepted values used by the application:

- Order status: `Noua`, `In procesare`, `Livrata`, `Anulata`
- Machine state: `Activa`, `Mentenanta`, `Defect`
- Inspection result: `Admis`, `Respins`

---

## Architecture

The code is split by responsibility:

| Module | Responsibility |
| --- | --- |
| `main.py` | Menu loop, input helpers, table rendering, and error display |
| `db.py` | Reusable SQL Server connection factory |
| `queries.py` | Read-only queries |
| `dml.py` | Insert, update, delete, validation, and the order transaction |
| `analytics.py` | pandas aggregation and CSV export |

Each database operation opens a connection, runs parameterized SQL, and closes the cursor and connection in a `finally` block.

```text
User input
    -> validation in Python
        -> parameterized SQL
            -> SQL Server (FabricaPiese)
                -> optional pandas processing
                    -> console tables / raport.csv
```

---

## Database

The application works against the `FabricaPiese` schema. The tables used by the Python menu are:

- `Departamente`, `Angajati`
- `Masinarii`
- `Piese`, `Loturi_Productie`, `Inspectii_Calitate`
- `Distribuitori`, `Comenzi`, `Detalii_Comanda`

Relevant relationships:

- A department has many employees and many machines
- A part has many production batches
- A batch has at most one quality inspection
- A distributor has many orders
- An order contains many parts through `Detalii_Comanda`

The Part I scripts also define `Furnizori`, `Materii_Prime`, and `Consum_Materiale`. Those tables belong to the full schema and are included in `sql/`.

SQL scripts:

| File | Purpose |
| --- | --- |
| `sql/01_DDL.sql` | Create the database and tables |
| `sql/02_DML.sql` | Insert sample data |
| `sql/03_Functionality.sql` | Part I SQL requirements |
| `sql/WIPE.sql` | Drop the database if it must be rebuilt |

---

## Data access

Queries and DML statements use bound parameters (`?`) rather than string concatenation.

Read operations include joins, outer joins, grouping, aggregation, filtering, and sorting:

1. Uninspected batches: `Loturi_Productie` joined to `Piese`, left-joined to `Inspectii_Calitate`
2. Department salary statistics: count, min, average, and max salary, with a `HAVING` threshold
3. Distributors: order count and total value for a given status and minimum amount

Write operations:

- `INSERT` into `Inspectii_Calitate`
- `UPDATE` of `Masinarii.stare`
- `DELETE` from `Inspectii_Calitate`
- Order placement across `Comenzi`, `Detalii_Comanda`, and `Piese`

---

## Validation

Values are checked in Python before they are sent to SQL Server. The database remains the final integrity layer through primary keys, foreign keys, `CHECK`, `UNIQUE`, and `NOT NULL` constraints.

Typical checks:

- Identifiers are positive integers
- Dates use the `YYYY-MM-DD` format
- Inspection result and machine state belong to the allowed sets
- Scrap quantity cannot exceed the produced quantity
- Inspection date cannot precede the production date
- The selected employee must exist and have the `Inginer` role
- A batch cannot receive a second inspection
- An order must contain at least one product, with no duplicate parts
- Requested quantity cannot exceed available stock

---

## Transaction

Placing an order is implemented as one transaction:

1. Create the order and read the generated `id_comanda`
2. Insert each order line with the catalog price
3. Decrease `Piese.stoc_disponibil`

If every step succeeds, the connection commits. If any step fails, for example because stock is insufficient, the connection rolls back and no partial order remains.

---

## Reporting

Option 8 loads non-cancelled order lines into pandas and produces a sales report by part:

- number of orders
- quantity sold
- total value
- average unit price
- share of total revenue

The report is printed in the console and written to `raport.csv`.

Example output:

```csv
cod_piesa,nume_piesa,numar_comenzi,cantitate_vanduta,valoare_totala,pret_mediu,pondere_venit_pct
R1851-323-10,Sanie Liniara cu Role FNS Marimea 35,2,50,21000.0,420.0,24.42
R1605-204-31,Sina Profilata cu Bile SNS Marimea 25,4,77,18715.0,243.75,21.76
R1651-214-20,Sanie Liniara cu Bile FNS Marimea 25,3,93,18181.5,195.5,21.14
```

---

## Error handling

The menu distinguishes three cases:

- `ValueError` for invalid input or failed business rules
- `pyodbc.Error` for database errors
- unexpected exceptions

In each case a message is shown and the user can return to the menu.

---

## Requirements

- Python 3
- Microsoft SQL Server
- ODBC Driver 18 for SQL Server
- Windows authentication for the local SQL Server instance

Python packages are listed in `requirements.txt`. The runtime dependencies used by the application are `pyodbc`, `pandas`, and `rich`.

---

## Setup

1. Start SQL Server and install ODBC Driver 18 for SQL Server.
2. Create and populate the database:

```text
sql/01_DDL.sql
sql/02_DML.sql
```

If the database already exists and must be recreated, run `sql/WIPE.sql` first.

3. Set the local server name in `db.py`:

```python
SERVER = r"BATTLESTATION"
DATABASE = "FabricaPiese"
```

4. Install dependencies and start the application:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

On Windows, `FabricaPiese.bat` can start the program after the virtual environment has been created.

The sample data includes eight production batches and seven inspections, so batch 8 appears as uninspected.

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
├── README.md
└── sql/
    ├── 01_DDL.sql
    ├── 02_DML.sql
    ├── 03_Functionality.sql
    └── WIPE.sql
```

---

## License

This repository is a course project published for portfolio use.

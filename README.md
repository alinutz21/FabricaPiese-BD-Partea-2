# FabricaPiese

Relational database and Python application for a linear-motion parts factory. Part I designs and populates the SQL Server schema. Part II connects Python to that database, exposes production, quality, and sales workflows through a console menu, and generates an aggregated sales report.

**Author:** Oniga Alin Nicolae  
**Context:** Databases course project, Parts I and II  
**Stack:** SQL Server, T-SQL, Python, pyodbc, pandas, Rich

---

## Overview

FabricaPiese models the cycle of a factory that produces profiled rails, linear carriages, and related components: departments and staff, suppliers and raw materials, machines, production batches, quality inspections, distributors, and customer orders.

The repository combines both parts of the project:

- **Part I** — schema design, sample data, ER diagram, and SQL requirements
- **Part II** — Python application over the same `FabricaPiese` database

The source files from each part are stored as delivered. Application code was not rewritten for this repository.

---

## Part I — Database

Part I contains the relational model, documentation, and SQL scripts.

| File | Purpose |
| --- | --- |
| `partea-1/Documentatie.docx` | Domain description, entities, relationships, schema, and normalization |
| `partea-1/DiagramaER.png` | Entity-relationship diagram |
| `partea-1/Baza/01_DDL.sql` | Create the database and tables |
| `partea-1/Baza/02_DML.sql` | Insert sample data |
| `partea-1/Baza/03_Functionality.sql` | Ten SQL requirements |
| `partea-1/Baza/WIPE.sql` | Drop the database if it must be rebuilt |
| `partea-1/proiect.pdf` | Part I assignment |
| `partea-1/Proiect.docx` | Part I assignment, editable copy |

The same SQL scripts are also available in `sql/` for the Part II setup steps.

### Schema

The database has 12 tables:

| Module | Tables |
| --- | --- |
| Structure and resources | `Departamente`, `Angajati`, `Masinarii` |
| Supply | `Furnizori`, `Materii_Prime` |
| Production and quality | `Piese`, `Consum_Materiale`, `Loturi_Productie`, `Inspectii_Calitate` |
| Sales and delivery | `Distribuitori`, `Comenzi`, `Detalii_Comanda` |

Relationships:

- One-to-many: department to employees, department to machines, supplier to raw materials, part to batches, machine to batches, employee to batches, employee to inspections, distributor to orders
- One-to-one: a production batch has at most one quality inspection (`UNIQUE` on `id_lot`)
- Many-to-many: parts and raw materials through `Consum_Materiale`; orders and parts through `Detalii_Comanda`

![FabricaPiese ER diagram](partea-1/DiagramaER.png)

Integrity is enforced with primary keys, foreign keys, composite keys, `UNIQUE`, `CHECK`, `NOT NULL`, and `DEFAULT` constraints. The schema is normalized to 3NF.

### SQL requirements

`03_Functionality.sql` includes operations such as:

1. Insert a quality inspection and update an order status
2. Delete the inspection added above
3. Parts that have never been ordered
4. Salary statistics for departments above an average salary threshold
5. Employees paid above the factory average
6. Classify batches as small, medium, or large
7. Production batches that have not been inspected
8. Material cost per part from selected supplier cities
9. Distributors with delivered orders above a value threshold
10. Inspected batches from a date range, with machine, operator, and engineer

---

## Part II — Python application

Part II is a console program over the Part I database. The menu covers queries, DML, a transaction, and CSV reporting.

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

Course documentation for Part II is in [`README.pdf`](README.pdf).

### Architecture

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

The Python menu uses these tables: `Piese`, `Loturi_Productie`, `Inspectii_Calitate`, `Angajati`, `Departamente`, `Masinarii`, `Distribuitori`, `Comenzi`, and `Detalii_Comanda`.

### Data access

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

### Validation

Values are checked in Python before they are sent to SQL Server. The database remains the final integrity layer.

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

### Transaction

Placing an order is implemented as one transaction:

1. Create the order and read the generated `id_comanda`
2. Insert each order line with the catalog price
3. Decrease `Piese.stoc_disponibil`

If every step succeeds, the connection commits. If any step fails, for example because stock is insufficient, the connection rolls back and no partial order remains.

### Reporting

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

### Error handling

The menu distinguishes three cases:

- `ValueError` for invalid input or failed business rules
- `pyodbc.Error` for database errors
- unexpected exceptions

In each case a message is shown and the user can return to the menu.

---

## Requirements

- Microsoft SQL Server
- ODBC Driver 18 for SQL Server
- Windows authentication for the local SQL Server instance
- Python 3, for Part II

Python packages are listed in `requirements.txt`. The runtime dependencies used by the application are `pyodbc`, `pandas`, and `rich`.

---

## Setup

1. Start SQL Server and install ODBC Driver 18 for SQL Server.
2. Create and populate the database with the Part I scripts, in order:

```text
partea-1/Baza/01_DDL.sql
partea-1/Baza/02_DML.sql
```

The same files are also in `sql/`. If the database already exists and must be recreated, run `partea-1/Baza/WIPE.sql` or `sql/WIPE.sql` first.

3. Optional: run `partea-1/Baza/03_Functionality.sql` to execute the Part I SQL requirements.

4. For Part II, set the local server name in `db.py`:

```python
SERVER = r"BATTLESTATION"
DATABASE = "FabricaPiese"
```

5. Install dependencies and start the application:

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
├── partea-1/
│   ├── Documentatie.docx
│   ├── DiagramaER.png
│   ├── proiect.pdf
│   ├── Proiect.docx
│   └── Baza/
│       ├── 01_DDL.sql
│       ├── 02_DML.sql
│       ├── 03_Functionality.sql
│       └── WIPE.sql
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

---

## License

This repository is a course project published for portfolio use.

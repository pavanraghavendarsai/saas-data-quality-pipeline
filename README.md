# SaaS Data Quality Audit & Cleaning Pipeline

## 1. Project Overview

This project demonstrates a Python-based data cleaning and quality validation pipeline using five related datasets from a simulated B2B SaaS subscription and billing database.

The project follows a systematic workflow:

**Inspect → Plan → Clean → Verify → Export**

The objective is to identify and resolve data-quality issues while preserving the relationships between the datasets.

### Datasets

The project works with five CSV datasets:

* Accounts
* Plans
* Subscriptions
* Invoices
* Payments

**Data source:** [Analytics Engineering – SaaS Subscriptions Dataset](https://www.analyticsengineering.com/datasets/saas-subscriptions)

## 2. Technologies Used

* Python
* Pandas
* SQLAlchemy and psycopg (connect Python to PostgreSQL)
* PostgreSQL 18
* Docker and Docker Compose
* uv (Python package and environment manager)
* pgAdmin
* CSV
* VS Code
* Git and GitHub

## 3. Project Structure

```text
saas-data-quality-pipeline/
│
├── data/
│   ├── raw/
│   │   ├── accounts.csv
│   │   ├── plans.csv
│   │   ├── subscriptions.csv
│   │   ├── invoices.csv
│   │   └── payments.csv
│   │
│   └── processed/
│       ├── accounts_clean.csv
│       ├── plans_clean.csv
│       ├── subscriptions_clean.csv
│       ├── invoices_clean.csv
│       └── payments_clean.csv
│
├── Dockerfile/
│   └── Dockerfile
│
├── src/
│   ├── data_cleaning.py
│   ├── data_ingestion.py
│   └── saas_production_grade_project/
│       └── __init__.py
│
├── .python-version
├── compose.yaml
├── pyproject.toml
├── uv.lock
├── .gitignore
└── README.md
```

**Raw data:** Original datasets. These are preserved and not modified directly.

**Processed data:** Cleaned datasets exported by the Python script.

**Source code:** Contains the data cleaning and validation logic (`src/data_cleaning.py`) and the script that loads the cleaned data into PostgreSQL (`src/data_ingestion.py`).

## 4. Data Cleaning Operations

The following operations were performed across the five datasets.

### Duplicate Removal

* Identified exact duplicate records.
* Removed duplicate rows using Pandas `drop_duplicates()`.
* Verified primary-key uniqueness after cleaning.

### Missing Value Handling

* Replaced 479 missing account regions with `unknown`.
* Preserved missing timestamps rather than inventing values.
* Retained missing subscription end dates where they represent active subscriptions.

### Categorical Standardisation

* Removed unnecessary leading and trailing whitespace.
* Standardised categorical values to consistent lowercase formatting where appropriate.
* Preserved uppercase formatting for region codes.

### Date Standardisation

* Converted date columns into Pandas datetime types.
* Resolved slash-separated date formats.
* Preserved genuinely missing dates as `NaT`.

## 5. Data Quality Validation

The project uses Python `assert` statements to verify the cleaned datasets.

Validation includes:

* Primary-key uniqueness.
* Expected missing date counts.
* Valid categorical values.
* Foreign-key relationships between related datasets.

### Relational Relationships

The five datasets follow this relationship structure:

| Parent Dataset | Primary Key     | Child Dataset | Foreign Key     |
| -------------- | --------------- | ------------- | --------------- |
| Accounts       | account_id      | Subscriptions | account_id      |
| Plans          | plan_id         | Subscriptions | plan_id         |
| Subscriptions  | subscription_id | Invoices      | subscription_id |
| Invoices       | invoice_id      | Payments      | invoice_id      |

Foreign-key validation confirmed that all child-table references matched existing records in their respective parent tables.

## 6. Cleaning Results

| Dataset       | Original Rows | Cleaned Rows |
| ------------- | ------------: | -----------: |
| Accounts      |         2,001 |        2,000 |
| Plans         |             5 |            4 |
| Subscriptions |         2,001 |        2,000 |
| Invoices      |         2,001 |        2,000 |
| Payments      |         2,001 |        2,000 |
| **Total**     |     **8,009** |    **8,004** |

The reduction in row counts resulted from removing exact duplicate records.

The cleaned datasets were exported as CSV files into `data/processed/`.

## 7. Installation and Execution

Follow these steps to run the project locally.

### Step 1: Clone the Repository

```bash
git clone https://github.com/pavanraghavendarsai/saas-data-quality-pipeline.git
```

### Step 2: Navigate into the Project

```bash
cd saas-data-quality-pipeline
```

### Step 3: Install uv and Dependencies

Install [uv](https://docs.astral.sh/uv/), then run this from the project root (the folder that contains `pyproject.toml`):

```bash
uv sync
```

This creates a `.venv/` folder and installs the packages listed in `pyproject.toml`. There is no need to activate the environment manually; `uv run` uses it automatically.

### Step 4: Run the Cleaning Pipeline

Run this command from the project's root directory:

```bash
uv run python src/data_cleaning.py
```

The script reads the original CSV files from `data/raw/`, performs cleaning and validation, and exports the resulting datasets into `data/processed/`.

### Step 5: Start PostgreSQL and pgAdmin with Docker Compose

Create a `.env` file in the project root. Git ignores it, so your passwords stay out of the repository:

```
POSTGRES_USER=root
POSTGRES_PASSWORD=root
POSTGRES_DB=saas_production_grade
PGADMIN_DEFAULT_EMAIL=admin@admin.com
PGADMIN_DEFAULT_PASSWORD=root
```

Start the database and pgAdmin. Naming the two services leaves out the `app` service, which Step 7 covers:

```bash
docker compose up -d postgres pgadmin
```

* PostgreSQL: `localhost:5432`, user `root`, password `root`, database `saas_production_grade`
* pgAdmin: http://localhost:8085, login `admin@admin.com` / `root`. To connect to the server in pgAdmin, use host `postgres` and port `5432`, because pgAdmin reaches the database over the Compose network.

Stop the services with `docker compose down`. Data is kept in named volumes, so it survives a stop. Use `docker compose down -v` only if you want to delete the data.

### Step 6: Load the Cleaned Data into PostgreSQL

Run Step 4 first, so `data/processed/` contains the cleaned files, and make sure the database from Step 5 is running.

`src/data_ingestion.py` reads the five CSV files in `data/processed/` and writes each one to a PostgreSQL table with the same name, without the `.csv` extension. Each run drops and recreates the tables, so running it again gives the same result.

The script reads its connection settings from environment variables. `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` are required. `DB_HOST` is optional and defaults to `localhost`. Set the variables in your terminal before you run the script. In PowerShell:

```powershell
$env:POSTGRES_USER="root"
$env:POSTGRES_PASSWORD="root"
$env:POSTGRES_DB="saas_production_grade"
```

Then run this from the project root:

```bash
uv run python src/data_ingestion.py
```

Each table prints a `table created:` line when it's written.

### Step 7: Run the Whole Pipeline in Docker

The Dockerfile builds an image that runs the cleaning script and then the ingestion script. The `app` service in `compose.yaml` runs that image and sets `DB_HOST=postgres`, so the script reaches the database container. You need the `.env` file from Step 5, but not Steps 3, 4 or 6.

Build the image from the project root. Compose does not build it for you and expects the name `saas:dev`:

```bash
docker build -f Dockerfile/Dockerfile -t saas:dev .
```

Start the whole stack:

```bash
docker compose up -d
```

Check the result. A successful run prints a `table created:` line for each table, then the `app` container exits:

```bash
docker compose logs app
```

`depends_on` starts PostgreSQL before `app`, but does not wait until it accepts connections. If the log shows `Connection refused`, run the pipeline again:

```bash
docker compose run --rm app
```

After you change the code or data, build the image again.

## 8. Key Learning Outcomes

Through this project, I gained practical experience with:

* Exploring and profiling datasets using Pandas.
* Identifying missing values and duplicate records.
* Cleaning inconsistent categorical data.
* Handling and converting date columns.
* Understanding primary keys and foreign keys.
* Validating relationships between multiple datasets.
* Using assertions to enforce data-quality rules.
* Exporting processed datasets.
* Organising a Python data project.

## 9. Future Improvements

Potential future extensions include:

* Refactoring the cleaning logic into reusable Python functions.
* Adding automated tests using Pytest.
* Implementing SQL-based data transformations.
* Introducing dbt for data modelling and testing.
* Using Apache Airflow for workflow orchestration.

---

**Project:** SaaS Data Quality Audit & Cleaning Pipeline
**Language:** Python
**Primary Library:** Pandas

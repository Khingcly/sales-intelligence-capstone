# Sales Intelligence Platform for Strategic Retail Decisions

**Capstone Project | 10Alytics Data Migration Specialization**  
**Tools:** Python · SQL · PostgreSQL · Pandas  
**Business Focus:** Retail Sales Industry

---

## Project Overview

A nationwide retail company needed a centralized analytics platform to understand customer behavior, product performance, and regional sales patterns across multiple years. This project builds the full data pipeline — from raw Excel data to a structured PostgreSQL data warehouse — enabling consistent, repeatable analysis across departments.

---

## Problem Statement

The business faced five key challenges:
- Sales insights were fragmented across spreadsheets with no single source of truth
- No unified data warehouse existed for cross-departmental analysis
- Profitability tracking by product, region, or customer was nearly impossible
- Manual reporting was time-consuming and error-prone
- Leadership could not quickly identify high-performing categories or profit leakages

---

## Dataset

- **Source:** `Sales_Dataset.xlsx`
- **Rows:** 1,194 transactions
- **Columns:** 12 (Order ID, Amount, Profit, Quantity, Category, Sub-Category, Payment Mode, Order Date, Customer Name, State, City, Year-Month)
- **Date range:** March 2020 – March 2025
- **Geographies:** 6 US states, 18 cities
- **Categories:** Electronics, Furniture, Office Supplies

---

## Project Deliverables

| File | Description |
|------|-------------|
| `schema.sql` | Star schema DDL — creates all dimension and fact tables in PostgreSQL |
| `data_cleaning.ipynb` | Jupyter notebook — data cleaning, transformation, aggregations, and CSV export |
| `load_to_db.py` | Python script — loads cleaned CSVs into PostgreSQL via SQLAlchemy |
| `README.md` | This file |

---

## Data Warehouse Design

Star schema with FACT_SALES at the center and 5 dimension tables:

```
                  dim_date
                     |
dim_customer — fact_sales — dim_product
                     |
              dim_location
                     |
              dim_payment
```

**Fact table:** `fact_sales` — one row per transaction line (amount, profit, quantity + FK references)  
**Dimensions:** date, customer, product (category/sub-category), location (city/state), payment mode

---

## How to Run

### Prerequisites
```bash
pip install pandas sqlalchemy psycopg2-binary openpyxl
```

### Step 1 — Set up the database
Run `schema.sql` in your PostgreSQL client (pgAdmin or psql):
```sql
\i schema.sql
```

### Step 2 — Clean the data
Open and run `data_cleaning.ipynb` in Jupyter. Update the file path at the top:
```python
FILE_PATH = 'Sales_Dataset.xlsx'
```
This generates a `cleaned_data/` folder with all dimension and fact CSVs.

### Step 3 — Load into PostgreSQL
Update your credentials in `load_to_db.py`:
```python
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "sales_db",
    "user": "postgres",
    "password": "your_password"
}
```
Then run:
```bash
python load_to_db.py
```

---

## Key Analysis Outputs

The notebook produces these aggregated insights:

- **Monthly profit trend** — revenue and profit across all months
- **Top 10 customers** — ranked by total profit contribution
- **Category performance** — quantity sold and profit margin by category and sub-category
- **Low profitability cities** — cities falling below the median city profit threshold
- **95th percentile revenue cities** — high-revenue locations for strategic focus

---

## Author

**Kingsley Andy**  
Data Migration Specialization | 10Alytics

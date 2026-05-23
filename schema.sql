-- ============================================================
-- Capstone Project: Sales Intelligence Platform
-- Deliverable: schema.sql
-- Author: Kingsley Andy
-- Description: Star schema dimensional model for retail sales
-- ============================================================

-- Drop tables if they exist (safe re-run)
DROP TABLE IF EXISTS fact_sales CASCADE;
DROP TABLE IF EXISTS dim_customer CASCADE;
DROP TABLE IF EXISTS dim_product CASCADE;
DROP TABLE IF EXISTS dim_location CASCADE;
DROP TABLE IF EXISTS dim_date CASCADE;
DROP TABLE IF EXISTS dim_payment CASCADE;

-- ============================================================
-- DIMENSION TABLES
-- ============================================================

-- dim_date: Calendar dimension for time-based analysis
CREATE TABLE dim_date (
    date_key        SERIAL PRIMARY KEY,
    order_date      DATE NOT NULL,
    year            INT NOT NULL,
    month           INT NOT NULL,
    month_name      VARCHAR(20),
    quarter         INT,
    year_month      VARCHAR(10),   -- e.g. '2023-06'
    UNIQUE (order_date)
);

-- dim_customer: One row per unique customer name
CREATE TABLE dim_customer (
    customer_key    SERIAL PRIMARY KEY,
    customer_name   VARCHAR(100) NOT NULL UNIQUE
);

-- dim_product: One row per unique category / sub-category pair
CREATE TABLE dim_product (
    product_key     SERIAL PRIMARY KEY,
    category        VARCHAR(50) NOT NULL,
    sub_category    VARCHAR(50) NOT NULL,
    UNIQUE (category, sub_category)
);

-- dim_location: One row per unique city / state pair
CREATE TABLE dim_location (
    location_key    SERIAL PRIMARY KEY,
    city            VARCHAR(100) NOT NULL,
    state           VARCHAR(100) NOT NULL,
    UNIQUE (city, state)
);

-- dim_payment: Lookup for payment modes
CREATE TABLE dim_payment (
    payment_key     SERIAL PRIMARY KEY,
    payment_mode    VARCHAR(50) NOT NULL UNIQUE
);

-- ============================================================
-- FACT TABLE
-- ============================================================

-- fact_sales: One row per transaction line
CREATE TABLE fact_sales (
    sale_key        SERIAL PRIMARY KEY,
    order_id        VARCHAR(20) NOT NULL,
    date_key        INT NOT NULL REFERENCES dim_date(date_key),
    customer_key    INT NOT NULL REFERENCES dim_customer(customer_key),
    product_key     INT NOT NULL REFERENCES dim_product(product_key),
    location_key    INT NOT NULL REFERENCES dim_location(location_key),
    payment_key     INT NOT NULL REFERENCES dim_payment(payment_key),
    amount          NUMERIC(12, 2) NOT NULL,
    profit          NUMERIC(12, 2) NOT NULL,
    quantity        INT NOT NULL
);

-- ============================================================
-- INDEXES (for common query patterns)
-- ============================================================

CREATE INDEX idx_fact_date     ON fact_sales(date_key);
CREATE INDEX idx_fact_customer ON fact_sales(customer_key);
CREATE INDEX idx_fact_product  ON fact_sales(product_key);
CREATE INDEX idx_fact_location ON fact_sales(location_key);
CREATE INDEX idx_fact_order    ON fact_sales(order_id);

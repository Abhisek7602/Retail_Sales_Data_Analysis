CREATE TABLE sales (
    invoice        BIGINT
    invoice_date    TIMESTAMP,
    customer_id    INTEGER,
    stock_code      VARCHAR(20),
    description    TEXT,
    quantity       INTEGER,
    price          NUMERIC(10,2),
    revenue        NUMERIC(12,2),
    country        VARCHAR(50)
);

select *
from sales;

DROP TABLE IF EXISTS dim_customer;
CREATE TABLE dim_customer (
    customer_key INT PRIMARY KEY,
    country VARCHAR(50)
);

INSERT INTO dim_customer
SELECT DISTINCT
    customer_id,
    country
FROM sales
WHERE customer_id IS NOT NULL;

SELECT * FROM dim_customer;

DROP TABLE IF EXISTS dim_product;

CREATE TABLE dim_product (
    product_key VARCHAR(20) PRIMARY KEY,
    product_name VARCHAR(255)
);

INSERT INTO dim_product
SELECT
    Stock_code,
    MAX(Description)
FROM sales
GROUP BY Stock_code;

SELECT *
FROM dim_product;


DROP TABLE IF EXISTS dim_date;

CREATE TABLE dim_date (
    date_key TIMESTAMP PRIMARY KEY,
    year INT,
    month INT,
    day INT,
    quarter INT
);

INSERT INTO dim_date (date_key, year, month, day, quarter)
SELECT DISTINCT
    invoice_date::DATE AS date_key,
    EXTRACT(YEAR FROM invoice_date)::INT,
    EXTRACT(MONTH FROM invoice_date)::INT,
    EXTRACT(DAY FROM invoice_date)::INT,
    EXTRACT(QUARTER FROM invoice_date)::INT
FROM sales
WHERE invoice_date IS NOT NULL;

select * from dim_date;

DROP TABLE IF EXISTS dim_country;

CREATE TABLE dim_country (
    country_key SERIAL PRIMARY KEY,
    country_name VARCHAR(50)
);

INSERT INTO dim_country (country_name)
SELECT DISTINCT Country
FROM sales
WHERE Country IS NOT NULL;

select * from dim_country;

DROP TABLE IF EXISTS fact_sales;

CREATE TABLE fact_sales (
    sales_id SERIAL PRIMARY KEY,

    invoice_no VARCHAR(20),

    customer_key INT,
    product_key VARCHAR(20),
    date_key DATE,

    quantity INT,
    price DECIMAL(10,2),
    revenue DECIMAL(12,2),

    CONSTRAINT fk_customer
        FOREIGN KEY (customer_key)
        REFERENCES dim_customer(customer_key),

    CONSTRAINT fk_product
        FOREIGN KEY (product_key)
        REFERENCES dim_product(product_key),

    CONSTRAINT fk_date
        FOREIGN KEY (date_key)
        REFERENCES dim_date(date_key)
);

INSERT INTO fact_sales
(
    invoice_no,
    customer_key,
    product_key,
    date_key,
    quantity,
    price,
    revenue
)
SELECT
    "invoice",
    "customer_id",
    "stock_code",
    "invoice_date"::DATE,
    "quantity",
    "price",
    "revenue"
FROM sales
WHERE "quantity" > 0
  AND "customer_id" IS NOT NULL
  AND "invoice_date" IS NOT NULL;

SELECT *
FROM fact_sales;

DROP TABLE IF EXISTS clean_sales_customer;

CREATE TABLE clean_sales_customer (
    customer_id INT PRIMARY KEY,
    last_purchase_date DATE,
    frequency INT,
    monetary DECIMAL(12,2)
);

SELECT
  customer_id,
  MAX(invoice_date) AS last_purchase_date,
  COUNT(DISTINCT invoice) AS frequency,
  SUM(quantity * price) AS monetary
FROM sales
GROUP BY customer_id;



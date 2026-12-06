/*select * FROM customer
select * FROM sales
select * FROM product
select * FROM store*/
CREATE TABLE retail_analytics_summary AS
SELECT 
    o.orderkey,
    o.orderdate,
    EXTRACT(YEAR FROM o.orderdate) AS order_year,
    EXTRACT(MONTH FROM o.orderdate) AS order_month,
    
    -- Customer Details (Table: customer)
    c.customerkey,
    CONCAT(c.givenname, ' ', c.surname) AS customer_name,
    c.gender,
    c.countryfull AS customer_country,
    
    -- Store Details (Table: store)
    s.storekey,
    s.description AS storename, -- Actual column 'description' hai
    s.state AS store_state,
    s.countryname AS store_country,
    
    -- Product Details (Table: product)
    p.productkey,
    p.productname,
    p.categoryname,
    p.subcategoryname,
    
    -- Sales & Financial Metrics (Table: sales)
    o.quantity,
    o.unitprice,
    o.netprice AS total_revenue,
    (o.unitcost * o.quantity) AS total_cost,
    (o.netprice - (o.unitcost * o.quantity)) AS total_profit

FROM sales o
JOIN customer c ON o.customerkey = c.customerkey
JOIN store s ON o.storekey = s.storekey
JOIN product p ON o.productkey = p.productkey;

SELECT * FROM retail_analytics_summary;



CREATE TABLE IF NOT EXISTS dim_warehouse(warehouse integer primary key, city text unique, region text);
CREATE TABLE IF NOT EXISTS dim_supplier(supplier integer primary key, vendor text unique);
CREATE TABLE IF NOT EXISTS dim_customer(customer integer primary key, segment text);
CREATE TABLE IF NOT EXISTS dim_date(day text primary key, month integer, year integer);
CREATE TABLE IF NOT EXISTS dim_product(product integer primary key, name text, category text, cost integer);
CREATE TABLE IF NOT EXISTS product_history(sk integer primary key,product integer references dim_product,cost integer,valid_from text,valid_to text default '9999-12-31',unique(product,valid_from));
CREATE TRIGGER IF NOT EXISTS seed_cost AFTER INSERT ON dim_product BEGIN
 INSERT INTO product_history(product,cost,valid_from) VALUES(new.product,new.cost,'0001-01-01');
END;
CREATE TRIGGER IF NOT EXISTS track_cost AFTER UPDATE OF cost ON dim_product WHEN new.cost<>old.cost BEGIN
 UPDATE product_history SET valid_to=date('now') WHERE product=new.product AND valid_to='9999-12-31' AND valid_from<date('now');
 INSERT INTO product_history(product,cost,valid_from) VALUES(new.product,new.cost,date('now')) ON CONFLICT(product,valid_from) DO UPDATE SET cost=excluded.cost;
END;
CREATE TABLE IF NOT EXISTS fact_sales(order_id text primary key,day text references dim_date,warehouse integer references dim_warehouse,supplier integer references dim_supplier,sk integer references product_history,customer integer references dim_customer,qty integer,price integer);
CREATE INDEX IF NOT EXISTS by_date ON fact_sales(day,warehouse);
CREATE TABLE IF NOT EXISTS fact_shipment(order_id text primary key references fact_sales,delay integer,freight integer);
CREATE TABLE IF NOT EXISTS fact_inventory(day text,warehouse integer references dim_warehouse,product integer references dim_product,stock integer,primary key(day,warehouse,product));
CREATE TABLE IF NOT EXISTS rejects(reason text,payload text);
CREATE TABLE IF NOT EXISTS runs(started text,source text,loaded integer,duplicates integer,rejected integer,seconds real,status text);
CREATE VIEW IF NOT EXISTS sales AS SELECT order_id,day,city,region,vendor,name,category,segment,qty,qty*price revenue,qty*(price-h.cost)-freight profit,delay,freight
FROM fact_sales JOIN fact_shipment USING(order_id) JOIN product_history h USING(sk) JOIN dim_product USING(product) JOIN dim_supplier USING(supplier) JOIN dim_customer USING(customer) JOIN dim_warehouse USING(warehouse);
CREATE VIEW IF NOT EXISTS stock AS SELECT day,city,name,category,stock units,stock*cost valuation,case when stock<25 then 'Reorder' when stock>180 then 'Surplus' else 'Healthy' end state FROM fact_inventory JOIN dim_warehouse USING(warehouse) JOIN dim_product USING(product);

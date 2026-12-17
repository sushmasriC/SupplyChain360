CREATE INDEX IF NOT EXISTS city_day ON sales(city,day);
CREATE MATERIALIZED VIEW IF NOT EXISTS daily AS
 SELECT city,day,sum(revenue) revenue,sum(profit) profit,count(*) orders FROM sales GROUP BY city,day;
CREATE OR REPLACE PROCEDURE refresh_daily() LANGUAGE plpgsql AS $$
BEGIN
 REFRESH MATERIALIZED VIEW supply360.daily;
 IF (SELECT count(*) FROM supply360.fact_sales) <> (SELECT count(*) FROM supply360.sales) THEN
 RAISE EXCEPTION 'Fact count mismatch';
 END IF;
END; $$;

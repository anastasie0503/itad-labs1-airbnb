import duckdb
import os

s3_key = os.getenv('S3_ACCESS_KEY', 's3admin')
s3_secret = os.getenv('S3_SECRET_KEY', 's3admin123')
s3_endpoint = os.getenv('S3_ENDPOINT', 'seaweedfs:8333') 

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"CREATE SECRET seaweed (TYPE s3, KEY_ID '{s3_key}', SECRET '{s3_secret}', ENDPOINT '{s3_endpoint}', URL_STYLE 'path', USE_SSL false);")

mart_path = 's3://mart/nyc-airbnb-listings/source_ingested_on=2026-11-03/listings.parquet'

print("0. Общий итог...")
print(con.execute(f"""
    SELECT 
        COUNT(id) AS total_listings,
        MEDIAN(price) FILTER (WHERE price > 0) AS median_price,
        AVG(availability_365) AS avg_availability
    FROM read_parquet('{mart_path}')
""").fetchall())

print("\n1. Основная группировка (по районам)...")
con.execute(f"""
    CREATE TEMP TABLE main_grouping AS
    SELECT 
        neighbourhood_group,
        COUNT(id) AS total_listings,
        MEDIAN(price) FILTER (WHERE price > 0) AS median_price,
        AVG(availability_365) AS avg_availability,
        ROUND((COUNT(id) * 100.0) / NULLIF(SUM(COUNT(id)) OVER (), 0), 2) AS pct_of_total
    FROM read_parquet('{mart_path}')
    GROUP BY neighbourhood_group
    ORDER BY total_listings DESC
""")
print(con.execute("SELECT * FROM main_grouping").fetchall())

print("\n2. Уточняющая группировка (по районам и типам жилья)...")
con.execute(f"""
    CREATE TEMP TABLE refined_grouping AS
    SELECT 
        neighbourhood_group,
        room_type,
        COUNT(id) AS total_listings,
        MEDIAN(price) FILTER (WHERE price > 0) AS median_price,
        AVG(availability_365) AS avg_availability
    FROM read_parquet('{mart_path}')
    GROUP BY neighbourhood_group, room_type
    ORDER BY neighbourhood_group, total_listings DESC
""")
print(con.execute("SELECT * FROM refined_grouping LIMIT 5").fetchall())

print("\n3. Отдельные значения (для будущего распределения)...")
con.execute(f"""
    CREATE TEMP TABLE individual_values AS
    SELECT price, availability_365
    FROM read_parquet('{mart_path}')
    WHERE price > 0
""")
print(con.execute("SELECT COUNT(*) as cnt FROM individual_values").fetchall())

print("\n4. Проверки...")
total_count = con.execute(f"SELECT COUNT(*) FROM read_parquet('{mart_path}')").fetchone()[0]
sum_groups = con.execute("SELECT SUM(total_listings) FROM main_grouping").fetchone()[0]
print(f"Проверка 1 (Сумма групп): Итог {total_count}, Сумма {sum_groups}. Совпадает: {total_count == sum_groups}")

sum_pct = con.execute("SELECT SUM(pct_of_total) FROM main_grouping").fetchone()[0]
print(f"Проверка 2 (Сумма долей): {sum_pct}%. Должно быть около 100%.")

valid_prices = con.execute(f"SELECT COUNT(*) FROM read_parquet('{mart_path}') WHERE price > 0").fetchone()[0]
print(f"Проверка 3 (Валидные цены): {valid_prices}.")
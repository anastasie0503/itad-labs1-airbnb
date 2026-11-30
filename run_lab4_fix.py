import duckdb
import os

s3_key = os.getenv('S3_ACCESS_KEY', 's3admin')
s3_secret = os.getenv('S3_SECRET_KEY', 's3admin123')
s3_endpoint = os.getenv('S3_ENDPOINT', 'seaweedfs:8333') 

con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute(f"""
CREATE SECRET seaweed (
    TYPE s3, KEY_ID '{s3_key}', SECRET '{s3_secret}', 
    ENDPOINT '{s3_endpoint}', URL_STYLE 'path', USE_SSL false
);
""")

staging_path = 's3://staging/nyc-airbnb-listings/source_ingested_on=2026-11-03/staging.parquet'
mart_path = 's3://mart/nyc-airbnb-listings/source_ingested_on=2026-11-03/listings.parquet'

print("1. Сборка витрины (сохраняем все строки и гранулярность)...")
con.execute(f"""
    COPY (
        SELECT 
            id,
            neighbourhood_group,
            room_type,
            price,
            availability_365,
            flag_null_price,
            flag_invalid_availability
        FROM read_parquet('{staging_path}')
    ) TO '{mart_path}' (FORMAT PARQUET);
""")

print("2. Проверки записанного Parquet...")
mart_count = con.execute(f"SELECT COUNT(*) FROM read_parquet('{mart_path}')").fetchone()[0]
stg_count = con.execute(f"SELECT COUNT(*) FROM read_parquet('{staging_path}')").fetchone()[0]
print(f"Строк в mart: {mart_count}, Строк в staging: {stg_count}. Совпадает: {mart_count == stg_count}")

null_check = con.execute(f"SELECT COUNT(*) FROM read_parquet('{mart_path}') WHERE id IS NULL").fetchone()[0]
print(f"Пропусков id: {null_check}")

min_max = con.execute(f"SELECT MIN(price), MAX(price) FROM read_parquet('{mart_path}')").fetchone()
print(f"Мин/Макс цена: {min_max}")

flags_count = con.execute(f"SELECT COUNT(*) FROM read_parquet('{mart_path}') WHERE flag_null_price = true").fetchone()[0]
print(f"Строк с флагом flag_null_price: {flags_count}")

neg_prices = con.execute(f"SELECT COUNT(*) FROM read_parquet('{mart_path}') WHERE price < 0").fetchone()[0]
print(f"Строк с отрицательной ценой: {neg_prices} (должно быть 0)")

print("\n3. Вывод примера для среза...")
res = con.execute(f"""
    SELECT neighbourhood_group, room_type, COUNT(*) as cnt
    FROM read_parquet('{mart_path}')
    GROUP BY 1, 2
    LIMIT 5
""").fetchall()
for row in res:
    print(row)

print("\nГОТОВО!")
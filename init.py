import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()
password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
username = os.getenv('DB_USERNAME')
database_name = os.getenv('DB_NAME')

connection = psycopg2.connect(host=host, port=5432, dbname=database_name, user=username, password=password, target_session_attrs="read-write")
cursor = connection.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS "crypto_price_record" (
                          "date" TIMESTAMP,
                          "id" NUMERIC NOT NULL,
                          "symbol" TEXT,
                          "slug" TEXT,
                          "price" NUMERIC NOT NULL,
                          "circulating_supply" NUMERIC,
                          "volume_24h" NUMERIC,
                          "market_cap" NUMERIC,
                          "percent_change_1h" NUMERIC,
                          "percent_change_24h" NUMERIC,
                          "percent_change_7d" NUMERIC,
                          "percent_change_30d" NUMERIC);''')

cursor.execute('''CREATE TABLE IF NOT EXISTS "general_data" (
                          "date_added" TIMESTAMP,
                          "id" NUMERIC NOT NULL,
                          "name" TEXT,
                          "symbol" TEXT,
                          "slug" TEXT,
                          "tags" TEXT,
                          "max_supply" NUMERIC,
                          "total_supply" NUMERIC,
                          "infinite_supply" BOOLEAN,
                          "platform" TEXT,
                          "icon" TEXT,
                          "description" TEXT
                          );''')

cursor.execute('''CREATE TABLE IF NOT EXISTS global_metrics (
                          "date" TIMESTAMP,
                          "btc_dominance" NUMERIC,
                          "eth_dominance" NUMERIC,
                          "others_dominance" NUMERIC,
                          "total_crypto_market_cap" NUMERIC,
                          "btc_market_cap" NUMERIC,
                          "altcoin_market_cap" NUMERIC,
                          "defi_market_cap" NUMERIC,
                          "stablecoin_market_cap" NUMERIC,
                          "btc_volume_24h" NUMERIC,
                          "altcoin_volume_24h" NUMERIC,
                          "total_volume_24h" NUMERIC,
                          "fear_and_greed_index" NUMERIC);''')
connection.commit()
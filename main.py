import json
from requests import Session
from fastapi import FastAPI
import uvicorn
import datetime
import asyncio
import time
import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

password = os.getenv('DB_PASSWORD')
host = os.getenv('DB_HOST')
username = os.getenv('DB_USERNAME')
database_name = os.getenv('DB_NAME')
CMC_api_key = os.getenv('CMC_API_KEY')

connection = psycopg2.connect(host=host, port=5432, dbname=database_name, user=username, password=password, target_session_attrs="read-write")
cursor = connection.cursor()
app = FastAPI()

latest_listing_url = 'https://pro-api.coinmarketcap.com/v1/cryptocurrency/listings/latest'
latest_quotes_url = 'https://pro-api.coinmarketcap.com/v2/cryptocurrency/quotes/latest'
global_metrics_url = 'https://pro-api.coinmarketcap.com/v1/global-metrics/quotes/latest'
fear_and_greed_url = 'https://pro-api.coinmarketcap.com/v3/fear-and-greed/latest'
crypto_info_url = 'https://pro-api.coinmarketcap.com/v2/cryptocurrency/info'

headers = {
    'Accepts': 'application/json',
    'X-CMC_PRO_API_KEY': CMC_api_key,
}
session = Session()
session.headers.update(headers)

cursor.execute('SELECT id FROM general_data;')
crypto_id_list = [int(id_tup[0]) for id_tup in cursor.fetchall()]

cursor.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = 'global_metrics';")
global_metrics_columns = [row[0] for row in cursor.fetchall()]

cursor.execute(f"SELECT column_name FROM information_schema.columns WHERE table_name = 'general_data';")
general_data_columns = [row[0] for row in cursor.fetchall()]

error_file = open('error_file.txt', 'w')

async def get_data_by_id(id, data_dict):
    for sub_dict in data_dict:
        if sub_dict['id'] == int(id):
            sub_dict["icon"] = json.loads(session.get(url=crypto_info_url, params={"id": sub_dict["id"]}).text)["data"][str(id)]["logo"]
            return sub_dict

async def add_not_tracked_crypto(crypto_data_dict, connection, cursor):
    for key, value in crypto_data_dict.items():
        if value is None or value == "None":
            crypto_data_dict[key] = "null"
    cursor.execute(f'''INSERT INTO general_data VALUES(
                       '{datetime.datetime.fromisoformat(crypto_data_dict["date_added"]).strftime("%Y-%m-%d %H:%M:%S")}',
                       {crypto_data_dict["id"]},
                       '{crypto_data_dict["name"]}',
                       '{crypto_data_dict["symbol"]}',
                       '{crypto_data_dict["slug"]}',
                       '{str(crypto_data_dict["tags"]).replace("'", '"')}',
                       {crypto_data_dict["max_supply"]},
                       {crypto_data_dict["total_supply"]},
                       {crypto_data_dict["infinite_supply"]},
                       '{str(crypto_data_dict["platform"]).replace("'", '"')}',
                       '{crypto_data_dict["icon"]}'
                       );''')
    connection.commit()

async def update_crypto_prices(session, cursor, connection):
    latest_listing_response = session.get(url=latest_listing_url, params={})
    latest_listing_dict = json.loads(latest_listing_response.text)
    top_100_cryptos_id = [crypto_data_dict['id'] for crypto_data_dict in latest_listing_dict['data']]

    for crypto_id_from_top_100 in top_100_cryptos_id:
        if crypto_id_from_top_100 not in crypto_id_list:
            crypto_id_list.append(crypto_id_from_top_100)
            non_existing_crpyto_dict = await get_data_by_id(id=crypto_id_from_top_100, data_dict=latest_listing_dict['data'])
            await add_not_tracked_crypto(crypto_data_dict=non_existing_crpyto_dict, connection=connection, cursor=cursor)

    latest_listing_params = {'id': ','.join(list(map(lambda id: str(id), crypto_id_list)))}
    latest_quotes_response = session.get(url=latest_quotes_url, params=latest_listing_params)

    for crypto_data_dict in json.loads(latest_quotes_response.text)['data'].values():
        if type(crypto_data_dict) == type({}):
            cursor.execute(f'''INSERT INTO crypto_price_record VALUES(
                            '{datetime.datetime.fromisoformat(crypto_data_dict["quote"]["USD"]["last_updated"]).strftime('%Y-%m-%d %H:%M:%S')}',
                            {crypto_data_dict["id"]},
                            '{crypto_data_dict["symbol"]}',
                            '{crypto_data_dict["slug"]}',
                            {crypto_data_dict["quote"]["USD"]["price"]},
                            {crypto_data_dict["circulating_supply"]},
                            {crypto_data_dict["quote"]["USD"]["volume_24h"]},
                            {crypto_data_dict["quote"]["USD"]["market_cap"]},
                            {crypto_data_dict["quote"]["USD"]["percent_change_1h"]},
                            {crypto_data_dict["quote"]["USD"]["percent_change_24h"]},
                            {crypto_data_dict["quote"]["USD"]["percent_change_7d"]},
                            {crypto_data_dict["quote"]["USD"]["percent_change_30d"]}
                            );''')
    connection.commit()

next_update_time = 0

async def update_global_metrics(session, cursor, connection):
    global next_update_time
    hours_before_update = 1
    t = time.time()

    if next_update_time < t:
        next_update_time = t + hours_before_update * 3600

        global_metrics_response = session.get(url=global_metrics_url, params={})
        fear_and_greed_response = session.get(url=fear_and_greed_url, params={})
        latest_quotes_response_BTC = session.get(url=latest_quotes_url, params={'id': '1'})

        dict_fear_and_greed_response = json.loads(fear_and_greed_response.text)
        dict_global_metrics_response = json.loads(global_metrics_response.text)
        latest_quotes_response_BTC_json = json.loads(latest_quotes_response_BTC.text)

        date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        btc_dominance = dict_global_metrics_response['data']['btc_dominance']
        eth_dominance = dict_global_metrics_response['data']['eth_dominance']
        others_dominance = 100 - btc_dominance - eth_dominance
        total_crypto_market_cap = dict_global_metrics_response['data']['quote']['USD']['total_market_cap']
        defi_market_cap = dict_global_metrics_response['data']['quote']['USD']['defi_market_cap']
        stablecoin_market_cap = dict_global_metrics_response['data']['quote']['USD']['stablecoin_market_cap']
        altcoin_market_cap = dict_global_metrics_response['data']['quote']['USD']['altcoin_market_cap']
        btc_market_cap = total_crypto_market_cap * btc_dominance / 100
        btc_volume_24h = latest_quotes_response_BTC_json['data']['1']['quote']['USD']['volume_24h']
        altcoin_volume_24h = dict_global_metrics_response['data']['quote']['USD']['altcoin_volume_24h']
        total_volume_24h = dict_global_metrics_response['data']['quote']['USD']['total_volume_24h']
        fear_and_greed_index = dict_fear_and_greed_response['data']['value']

        cursor.execute(f'''INSERT INTO global_metrics VALUES(
                       '{date}',
                       {btc_dominance},
                       {eth_dominance},
                       {others_dominance},
                       {total_crypto_market_cap},
                       {btc_market_cap},
                       {altcoin_market_cap},
                       {defi_market_cap},
                       {stablecoin_market_cap},
                       {btc_volume_24h},
                       {altcoin_volume_24h},
                       {total_volume_24h},
                       {fear_and_greed_index}
                       );''')
        connection.commit()
        return True
    else:
        return False

async def update_and_store_data():
    minutes = 30
    try:
        await update_crypto_prices(session=session, cursor=cursor, connection=connection)
    except Exception as e:
        error_file.write(f"update_crypto_prices error: {e} - {datetime.datetime.today().strftime('%Y-%m-%d %H:%M:%S')}\n")

    try:
        await update_global_metrics(session=session, cursor=cursor, connection=connection)
    except Exception as e:
        error_file.write(f"update_global_metrics error: {e} - {datetime.datetime.today().strftime('%Y-%m-%d %H:%M:%S')}\n")

    await asyncio.sleep(minutes * 60)

async def run_main():
    while True:
        await update_and_store_data()

@app.on_event('startup')
async def app_startup():
    asyncio.create_task(run_main())

if __name__ == '__main__':
    uvicorn.run('main:app', port=5000)
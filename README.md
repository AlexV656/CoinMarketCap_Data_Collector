# CoinMarketCap Data Collector

Script that automatically collects and stores cryptocurrency prices, market data, and global metrics into a PostgreSQL database. Runs as a FastAPI application, updating price data every 30 minutes and global metrics every hour.

**Main project repo:** [AlexV656/uvicorn_backend](https://github.com/AlexV656/uvicorn_backend)  
**Frontend repo:** [AlexV656/nginx_frontend](https://github.com/AlexV656/nginx_frontend)  
**ETF data collector:** [AlexV656/Crypto_ETF_Data_Collector](https://github.com/AlexV656/Crypto_ETF_Data_Collector)

---

## Data sources

- **Crypto prices & market data** — [CoinMarketCap API](https://coinmarketcap.com/api/)
- **Global metrics** — [CoinMarketCap API](https://coinmarketcap.com/api/)
- **Fear & Greed index** — [CoinMarketCap API](https://coinmarketcap.com/api/)

---

## Tech stack

- **FastAPI + Uvicorn** — runs the update loop as a background task
- **CoinMarketCap API** — crypto prices, market caps, global metrics, fear & greed index
- **psycopg2** — PostgreSQL adapter
- **requests** — HTTP session for API calls

---

## How it works

On startup the app launches a background loop. Each cycle:

1. Fetches top 100 cryptocurrencies from CoinMarketCap
2. Checks for any new cryptocurrencies not yet in the database — adds them automatically to `general_data`
3. Fetches latest quotes for all tracked cryptocurrencies and writes to `crypto_price_record`
4. Fetches global market metrics (dominance, market caps, volumes, fear & greed index) and writes to `global_metrics`
5. Sleeps 30 minutes then repeats

Errors are logged to `error_file.txt` rather than crashing the loop.

---

## Project structure

```
CoinMarketCap_Data_Collector/
├── main.py          # FastAPI app, update loop, data collection logic
├── init.py          # Database table initialization script
├── requirements.txt
└── .env
```

---

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL
- CoinMarketCap API key

### Install dependencies

```bash
pip install -r requirements.txt
```

### Environment variables

Create a `.env` file:

```env
DB_PASSWORD=your_db_password
DB_HOST=127.0.0.1
DB_USERNAME=postgres
DB_NAME=crypto_data
CMC_API_KEY=your_coinmarketcap_api_key
```

### Initialize the database

Run once to create the required tables:

```bash
python init.py
```

### Run

```bash
uvicorn main:app --host 0.0.0.0 --port 5000
```

---

## Database tables

| Table | Description |
|---|---|
| `crypto_price_record` | Price, market cap, volume and % changes per crypto per update |
| `general_data` | Static info per cryptocurrency — name, symbol, slug, tags, icon |
| `global_metrics` | Global market metrics — dominance, market caps, volumes, fear & greed |

---

## Author
 
**AlexV656** — [github.com/AlexV656](https://github.com/AlexV656)
# MiniGateway

**A hands-on API Server and API Gateway laboratory using Flask, SQLite and Kong Gateway OSS.**

MiniGateway uses a small fictional banking dataset to demonstrate API infrastructure. Banking is only the sample business context; the workshop focuses on API servers, gateway routing, authentication, rate limiting and request testing.

## Architecture

```text
Browser / Postman / curl
          |
          v
Kong Gateway :8000
  - Key authentication
  - Rate limiting (10 requests/minute per consumer)
  - Routing and CORS
          |
          v
Flask API Server :5000
          |
          v
SQLite (bank.db)
```

The dashboard is served by Flask. Dashboard API calls go through Kong.

## Files

- `app.py` — Flask dashboard delivery and REST API.
- `database.py` — SQLite schema and sample data initialization.
- `index.html`, `style.css`, `app.js` — browser dashboard.
- `kong.yml` — Kong DB-less declarative configuration.
- `docker-compose.yml` — Kong container deployment.
- `requirements.txt` — Python dependencies.
- `.gitignore` — local and generated files excluded from Git.

`bank.db` is generated automatically and should not be committed.

## Sample data

- 10 customers: C001–C010, ordered alphabetically from Adi to Joko.
- 12 accounts: AC001–AC012.
- 30 seeded demonstration transactions.

All data is fictional. Transfers update the local SQLite database and are not real banking transactions.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | API and database health |
| GET | `/api/customers` | List customers |
| GET | `/api/accounts` | List accounts |
| GET | `/api/accounts/AC001/balance` | Account balance |
| GET | `/api/transactions/AC001` | Transaction history for an account |
| POST | `/api/transfer` | Simulate a transfer |

## Run in Google Cloud Shell

Clone the repository and enter the project directory:

```bash
git clone https://github.com/priandoyo/minigateway.git
cd minigateway
```

Install Python dependencies and initialize the database:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python database.py
```

Start Flask in one terminal:

```bash
python app.py
```

Use Cloud Shell Web Preview on port **5000** to open the dashboard.

Start Kong in a second terminal:

```bash
docker compose up -d
```

Use Cloud Shell Web Preview on port **8000** for the Kong proxy. The dashboard detects the Cloud Shell port-preview hostname and sends API requests to port 8000.

Check Kong:

```bash
curl -i http://localhost:8000/api/health \
  -H 'apikey: minigateway-demo-key'
```

## Test gateway authentication

Without a key, Kong should reject the request:

```bash
curl -i http://localhost:8000/api/customers
```

With the demo key, Kong should forward the request to Flask:

```bash
curl -i http://localhost:8000/api/customers \
  -H 'apikey: minigateway-demo-key'
```

The rate-limiting plugin is configured for 10 requests per minute per consumer. The `local` policy is suitable for this single-node workshop, not a multi-node production deployment.

## Test a transfer

```bash
curl -i -X POST http://localhost:8000/api/transfer \
  -H 'apikey: minigateway-demo-key' \
  -H 'Content-Type: application/json' \
  -d '{"from_account_id":"AC001","to_account_id":"AC003","amount":500000}'
```

## Useful commands

```bash
docker compose ps
docker compose logs -f kong
docker compose down
```

To reset the sample database, stop Flask and remove `bank.db`; it will be recreated from the seed data at the next application start:

```bash
rm -f bank.db
```

## Workshop security note

The API key in this project is a public demonstration credential intentionally included in the browser code and Kong configuration. It is not a secret and must never be reused in production. The Kong Admin API is not published by this Compose file. The sample application is for local or controlled training use, not real financial activity or public production deployment.

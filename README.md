# MiniGateway

**A hands-on API Server, API Gateway and Infrastructure Discovery laboratory using Flask, SQLite, Docker and Kong Gateway OSS.**

MiniGateway is a practical workshop environment for understanding how APIs are developed, exposed, secured, routed and monitored.

It uses a small fictional banking dataset to demonstrate API infrastructure. Banking is only the sample business context; the workshop focuses on API servers, gateway routing, authentication, rate limiting, infrastructure discovery and operational monitoring.

## 1. Screenshots

### MiniGateway Dashboard

The dashboard provides a visual interface for exploring API endpoints, customers, accounts, transactions and gateway operations.

![MiniGateway Dashboard](minigateway-dashboard.jpg)

### API Gateway Testing

This screenshot demonstrates API testing through Kong Gateway, including successful authentication and gateway responses.

![MiniGateway Gateway Testing](minigateway-test.jpg)

## 2. Architecture

```text
Browser / Postman / curl
          |
          v
Kong Gateway :8000
  - API Key Authentication
  - Rate Limiting
  - API Routing
  - CORS
          |
          v
Flask API Server :5000
  - Business Logic
  - Request Validation
  - Database Operations
          |
          v
SQLite Database (bank.db)
```

The dashboard is served by Flask. Dashboard API requests go through Kong.

### Infrastructure components

| Component | Technology | Port / Location | Responsibility |
|---|---|---|---|
| API Gateway | Kong OSS | 8000 | Authentication, routing and rate limiting |
| API Server | Python Flask | 5000 | API implementation and business logic |
| Database | SQLite | bank.db | Sample business data |
| Container | Docker | minigateway-kong | Runs Kong Gateway |
| Dashboard | HTML, CSS, JavaScript | Served by Flask | API management and testing interface |
| Host environment | Google Cloud Shell | Linux | Runs the workshop environment |

## 3. Project Files

All project files are maintained in one flat directory.

| File | Description |
|---|---|
| `app.py` | Flask dashboard delivery and REST API |
| `database.py` | SQLite schema and sample data initialization |
| `index.html` | Dashboard interface |
| `style.css` | Dashboard styling |
| `app.js` | Dashboard interactions and API calls |
| `kong.yml` | Kong DB-less declarative configuration |
| `docker-compose.yml` | Kong container deployment |
| `requirements.txt` | Python dependencies |
| `inventory.sh` | Infrastructure inventory script |
| `minigateway-dashboard.jpg` | Dashboard screenshot |
| `minigateway-test.jpg` | API gateway testing screenshot |
| `README.md` | Workshop documentation |
| `.gitignore` | Local and generated files excluded from Git |

`bank.db` is generated automatically and should not be committed.

## 4. Sample Database

| Table | Records | Description |
|---|---:|---|
| customers | 10 | Customer information |
| accounts | 12 | Customer bank accounts |
| transactions | 30 | Sample transaction history |

All data is fictional. Transfers update the local SQLite database and are not real banking transactions.

## 5. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | API and database health |
| GET | `/api/customers` | List customers |
| GET | `/api/accounts` | List accounts |
| GET | `/api/accounts/AC001/balance` | Account balance |
| GET | `/api/transactions/AC001` | Transaction history |
| POST | `/api/transfer` | Simulate a transfer |

## 6. Workshop Setup: Google Cloud Shell

### Step 1. Clone the repository

```bash
git clone https://github.com/priandoyo/minigateway.git
cd minigateway
```

### Step 2. Install dependencies

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Step 3. Initialize database

```bash
python database.py
```

### Step 4. Start Flask API Server

```bash
python app.py
```

Open Cloud Shell Web Preview on port **5000** to access the dashboard.

### Step 5. Start Kong Gateway

Open another terminal:

```bash
cd ~/minigateway
docker compose up -d
```

Check the container:

```bash
docker compose ps
```

Kong proxy is available on port **8000**.

## 7. Gateway Testing

### Test 1. Valid API key

```bash
curl -i http://localhost:8000/api/health \
  -H "apikey: minigateway-demo-key"
```

Expected: HTTP 200 OK.

### Test 2. Missing API key

```bash
curl -i http://localhost:8000/api/health
```

Expected: HTTP 401 Unauthorized.

### Test 3. Rate limiting

```bash
for i in {1..12}; do
  echo "Request $i"
  curl -s -o /dev/null \
    -w "HTTP %{http_code}\n" \
    http://localhost:8000/api/health \
    -H "apikey: minigateway-demo-key"
done
```

Expected: requests within the configured limit return HTTP 200; requests exceeding 10 requests per minute return HTTP 429.

### Test 4. Direct Flask access

```bash
curl -i http://localhost:5000/api/health
```

Expected: HTTP 200 OK.

This bypasses Kong and calls Flask directly.

## 8. Infrastructure Discovery and Inventory

MiniGateway includes an infrastructure inventory script to discover the running environment.

The script collects:

- Hostname and operating system.
- IP addresses and network interfaces.
- Docker containers and networks.
- Running application processes.
- Listening TCP ports.
- Kong version and status.
- SQLite database tables and record counts.
- Docker CPU and memory usage.

### Run the inventory

```bash
cd ~/minigateway
chmod +x inventory.sh
./inventory.sh
```

### Observed workshop environment

| Component | Observed value |
|---|---|
| Hostname | `cs-627222639560-default` |
| OS | Ubuntu 24.04.5 LTS |
| Kernel | 6.18.66+ |
| Host IP | `10.88.0.4` |
| Docker bridge | `172.17.0.1` |
| MiniGateway bridge | `172.18.0.1` |
| Kong container | `minigateway-kong` |
| Kong version | 3.9.5 |
| Flask port | 5000 |
| Kong proxy port | 8000 |
| SQLite database | `bank.db` |

These are observed example values from one Cloud Shell session. IP addresses and environment details may change.

### Container resource monitoring

```bash
docker stats --no-stream
```

### Other useful discovery commands

```bash
hostname -I
ip -brief address
docker ps -a
docker network ls
sudo ss -lntp
ps aux
```

## 9. Infrastructure Summary

| Component | Count |
|---|---:|
| Cloud Shell execution environment | 1 |
| Flask application server | 1 |
| Kong API Gateway | 1 |
| Docker container | 1 |
| SQLite database file | 1 |
| Main application ports | 2 |

Flask runs directly in the Cloud Shell environment, while Kong runs inside Docker.

**Logical separation does not necessarily mean physical separation.**

In an enterprise deployment, the gateway, application server and database could run on separate VMs, containers or Kubernetes workloads.

## 10. Useful Operational Commands

### Docker

```bash
docker compose ps
docker compose logs -f kong
docker compose restart kong
docker compose down
```

### API

```bash
curl -i http://localhost:5000/api/health

curl -i http://localhost:8000/api/health \
  -H "apikey: minigateway-demo-key"
```

### Database reset

```bash
rm -f bank.db
```

Restart the application to recreate the sample database.

## 11. Workshop Learning Objectives

Participants should understand:

1. API Server vs API Gateway.
2. REST API development using Flask.
3. Kong deployment using Docker.
4. API routing and upstream services.
5. API key authentication.
6. Rate limiting.
7. API testing using curl and the dashboard.
8. Infrastructure discovery and IP inventory.
9. Container monitoring and resource consumption.
10. Database inspection using SQLite.

## 12. Security Notes

- The API key is a public demonstration credential, not a production secret.
- Never reuse the demo API key in production.
- The Kong Admin API is not published by this Compose file.
- Direct Flask access bypasses Kong gateway policies. Restrict direct access in a real deployment.
- Rate limiting uses the `local` policy, suitable for this single-node workshop.
- The sample application is

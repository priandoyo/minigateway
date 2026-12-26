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
11. API key protection and secrets management.
12. Basic API security principles.

## 12. API Security and Secrets Management

API security involves protecting API endpoints, authenticating consumers, controlling access and safeguarding credentials.

MiniGateway demonstrates API security through Kong Gateway's authentication and rate-limiting plugins.

### 12.1 API Key Authentication

An API key is a credential used to identify and authenticate an API consumer.

MiniGateway uses the Kong Key Authentication plugin.

The current demonstration API key is:

```text
minigateway-demo-key
```

It is configured in `kong.yml`:

```yaml
consumers:
  - username: workshop-student
    keyauth_credentials:
      - key: minigateway-demo-key
```

The configuration defines:

| Component | Value | Purpose |
|---|---|---|
| Consumer | `workshop-student` | Identifies the API consumer |
| Authentication plugin | `key-auth` | Validates API credentials |
| API key | `minigateway-demo-key` | Authenticates the consumer |
| Header | `apikey` | Carries the credential in API requests |

Example API request:

```bash
curl -i http://localhost:8000/api/health \
  -H "apikey: minigateway-demo-key"
```

Kong validates the key and associates the request with the corresponding consumer before forwarding it to Flask.

### 12.2 API Key Protection

API keys should be treated as secrets because anyone possessing a valid key may be able to access protected API endpoints.

The current MiniGateway key is a demonstration credential, intentionally included in the repository for workshop purposes.

**Important:** Never use this demonstration key in production.

The current key is present in:

- `kong.yml` — Kong consumer credential.
- `app.js` — Dashboard API credential.

Anything embedded in browser JavaScript can be inspected through browser developer tools. Therefore, the API key in `app.js` is not confidential.

For production systems:

- Do not embed privileged API keys in frontend JavaScript.
- Do not commit real API keys to public GitHub repositories.
- Use a trusted backend or secure client to handle credentials.
- Restrict access to API servers so consumers cannot bypass gateway policies.
- Use HTTPS to protect credentials in transit.
- Rotate or revoke compromised credentials.

### 12.3 Other Secrets to Protect

API keys are only one type of sensitive credential.

| Secret | Purpose |
|---|---|
| API keys | Authenticate API consumers |
| Database passwords | Access database systems |
| JWT signing keys | Sign and validate authentication tokens |
| OAuth client secrets | Authenticate applications |
| TLS private keys | Protect encrypted communications |
| SSH private keys | Authenticate server access |
| Kong Admin API credentials | Protect gateway administration |
| Database encryption keys | Decrypt protected database information |

### 12.4 Configuration vs Secrets

Not all configuration information needs to be confidential.

| Configuration | Example | Classification |
|---|---|---|
| API endpoint | `/api/customers` | Configuration |
| Server hostname | `localhost` | Configuration |
| Port number | `8000` | Configuration |
| Consumer name | `workshop-student` | Configuration |
| Rate limit | 10 requests/minute | Configuration |
| API key | `minigateway-demo-key` | Secret |
| Database password | Database credential | Secret |
| JWT signing key | Token signing credential | Secret |

Configuration describes how an application operates. Secrets provide access, authentication, signing or decryption capabilities.

### 12.5 Secrets Management

Secrets should be stored and managed separately from application source code.

Common secrets management approaches include:

| Tool | Purpose |
|---|---|
| Environment variables | Inject credentials into applications |
| `.env` files | Local development configuration |
| Docker Secrets | Supply secrets to containers |
| Kubernetes Secrets | Manage credentials in Kubernetes |
| HashiCorp Vault | Centralized secrets management |
| Google Secret Manager | Google Cloud secrets management |
| AWS Secrets Manager | AWS secrets management |
| Azure Key Vault | Microsoft cloud secrets management |

Environment variables and ordinary `.env` files are convenient, but are not encrypted secret vaults by themselves.

### 12.6 Protect Secrets in Git

Never commit real credentials to GitHub.

Add the following entries to `.gitignore`:

```gitignore
.env
.env.*
!.env.example
*.pem
*.key
```

An `.env.example` file may contain placeholder values to document required configuration without exposing actual credentials.

Example:

```text
API_KEY=replace-with-your-demo-key
DATABASE_PASSWORD=replace-with-your-password
```

If a real API key is accidentally exposed, revoke or rotate it. Deleting it from the latest source file does not invalidate the credential or remove it from Git history.

### 12.7 API Consumer Management

Kong supports multiple consumers, each with its own API key.

Example:

```yaml
consumers:
  - username: workshop-student
    keyauth_credentials:
      - key: minigateway-demo-key

  - username: workshop-admin
    keyauth_credentials:
      - key: minigateway-admin-key
```

This demonstrates how different API consumers can authenticate independently.

For a production environment, use securely generated credentials, avoid storing plaintext secrets in public configuration files, and implement appropriate credential rotation and revocation procedures.

### 12.8 Additional API Security Considerations

Beyond API key authentication and rate limiting, production API security should consider:

| Security control | Purpose |
|---|---|
| HTTPS / TLS | Encrypt API communications |
| Authentication | Verify API consumers |
| Authorization | Control which resources consumers can access |
| Rate limiting | Restrict excessive requests |
| Input validation | Prevent invalid or malicious input |
| CORS | Control browser cross-origin access |
| Request logging | Support monitoring and investigation |
| Audit logging | Track security-relevant activities |
| Network restrictions | Limit direct access to backend services |
| Secrets management | Protect credentials and cryptographic keys |

CORS is a browser access control mechanism, not a replacement for authentication or authorization.

## 13. Security Notes

- The API key is a public demonstration credential, not a production secret.
- Never reuse the demo API key in production.
- The current dashboard exposes its demo API key in browser JavaScript.
- The Kong Admin API is not published by this Compose file.
- Direct Flask access bypasses Kong gateway policies. Restrict direct access in a real deployment.
- Rate limiting uses the `local` policy, suitable for this single-node workshop.
- The sample application is for local or controlled training use, not real financial activity or public production deployment.
- Production deployments should implement proper secrets management, TLS, access controls, monitoring and credential rotation.

---

**Repository:** https://github.com/priandoyo/minigateway

**Technology stack:** Python · Flask · SQLite · Docker · Kong Gateway OSS · HTML · CSS · JavaScript

**Environment:** Google Cloud Shell

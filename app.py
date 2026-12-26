"""MiniGateway Flask application: dashboard plus demonstration REST API."""
from pathlib import Path
from uuid import uuid4

from flask import Flask, jsonify, request, send_from_directory

from database import connect, init_db

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
init_db()


@app.get("/")
def dashboard():
    return send_from_directory(BASE_DIR, "index.html")


@app.get("/style.css")
def stylesheet():
    return send_from_directory(BASE_DIR, "style.css")


@app.get("/app.js")
def javascript():
    return send_from_directory(BASE_DIR, "app.js")


@app.get("/api/health")
def health():
    try:
        with connect() as conn:
            conn.execute("SELECT 1").fetchone()
        return jsonify({"status": "ok", "service": "MiniGateway API Server", "database": "connected"})
    except Exception:
        app.logger.exception("Database health check failed")
        return jsonify({"status": "error", "service": "MiniGateway API Server", "database": "unavailable"}), 503


@app.get("/api/customers")
def customers():
    with connect() as conn:
        rows = conn.execute("""
            SELECT customer_id, name, email, phone, address, created_at, status
            FROM customers ORDER BY customer_id
        """).fetchall()
    return jsonify({"count": len(rows), "data": [dict(row) for row in rows]})


@app.get("/api/accounts")
def accounts():
    with connect() as conn:
        rows = conn.execute("""
            SELECT a.account_id, a.customer_id, c.name AS customer_name,
                   a.account_number, a.account_type, a.balance, a.currency, a.status
            FROM accounts a JOIN customers c ON c.customer_id = a.customer_id
            ORDER BY a.account_id
        """).fetchall()
    return jsonify({"count": len(rows), "data": [dict(row) for row in rows]})


@app.get("/api/accounts/<account_id>/balance")
def account_balance(account_id):
    with connect() as conn:
        row = conn.execute("""
            SELECT a.account_id, a.account_number, a.account_type, a.balance,
                   a.currency, a.status, c.customer_id, c.name AS customer_name
            FROM accounts a JOIN customers c ON c.customer_id = a.customer_id
            WHERE a.account_id = ?
        """, (account_id.upper(),)).fetchone()
    if row is None:
        return jsonify({"status": "error", "message": "Account not found"}), 404
    return jsonify({"status": "success", "data": dict(row)})


@app.get("/api/transactions/<account_id>")
def transactions(account_id):
    with connect() as conn:
        account = conn.execute(
            "SELECT account_id FROM accounts WHERE account_id = ?", (account_id.upper(),)
        ).fetchone()
        if account is None:
            return jsonify({"status": "error", "message": "Account not found"}), 404
        rows = conn.execute("""
            SELECT transaction_id, from_account_id, to_account_id, amount,
                   transaction_type, status, created_at
            FROM transactions
            WHERE from_account_id = ? OR to_account_id = ?
            ORDER BY created_at DESC
        """, (account_id.upper(), account_id.upper())).fetchall()
    return jsonify({"account_id": account_id.upper(), "count": len(rows), "data": [dict(row) for row in rows]})


@app.post("/api/transfer")
def transfer():
    payload = request.get_json(silent=True) or {}
    from_id = str(payload.get("from_account_id", "")).upper().strip()
    to_id = str(payload.get("to_account_id", "")).upper().strip()
    try:
        amount = int(payload.get("amount", 0))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "message": "Amount must be a whole number"}), 400

    if not from_id or not to_id or from_id == to_id:
        return jsonify({"status": "error", "message": "Provide two different account IDs"}), 400
    if amount <= 0:
        return jsonify({"status": "error", "message": "Amount must be greater than zero"}), 400

    conn = connect()
    try:
        conn.execute("BEGIN IMMEDIATE")
        sender = conn.execute("SELECT * FROM accounts WHERE account_id = ?", (from_id,)).fetchone()
        receiver = conn.execute("SELECT * FROM accounts WHERE account_id = ?", (to_id,)).fetchone()
        if sender is None or receiver is None:
            conn.rollback()
            return jsonify({"status": "error", "message": "Sender or receiver account not found"}), 404
        if sender["status"] != "active" or receiver["status"] != "active":
            conn.rollback()
            return jsonify({"status": "error", "message": "Both accounts must be active"}), 400
        if sender["balance"] < amount:
            conn.rollback()
            return jsonify({"status": "error", "message": "Insufficient balance"}), 400

        conn.execute("UPDATE accounts SET balance = balance - ? WHERE account_id = ?", (amount, from_id))
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE account_id = ?", (amount, to_id))
        transaction_id = f"TX{uuid4().hex[:8].upper()}"
        created_at = __import__("datetime").datetime.now().isoformat(timespec="seconds")
        conn.execute("""
            INSERT INTO transactions VALUES (?, ?, ?, ?, 'transfer', 'success', ?)
        """, (transaction_id, from_id, to_id, amount, created_at))
        conn.commit()
        return jsonify({
            "status": "success", "transaction_id": transaction_id,
            "from_account_id": from_id, "to_account_id": to_id,
            "amount": amount, "currency": "IDR", "message": "Transfer successful"
        }), 201
    except Exception:
        conn.rollback()
        app.logger.exception("Transfer failed")
        return jsonify({"status": "error", "message": "Unable to process transfer"}), 500
    finally:
        conn.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

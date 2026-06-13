import os
import uuid
import json
import psycopg2
from flask import Flask, send_file, jsonify, request, redirect

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")


def get_db():
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = True
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS reading_state (
            id TEXT PRIMARY KEY,
            state JSONB NOT NULL DEFAULT '{}'::jsonb
        )
    """)
    cur.close()
    conn.close()


@app.route("/")
def index_no_id():
    new_id = uuid.uuid4().hex[:10]
    return redirect(f"/{new_id}")


@app.route("/<user_id>")
def index_with_id(user_id):
    if len(user_id) > 20 or not user_id.isalnum():
        return "Ogiltigt ID", 400
    return send_file("index.html")


@app.route("/api/state/<user_id>", methods=["GET"])
def get_state(user_id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT state FROM reading_state WHERE id = %s", (user_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    if row:
        return jsonify(row[0])
    return jsonify({})


@app.route("/api/state/<user_id>", methods=["POST"])
def save_state(user_id):
    if len(user_id) > 20 or not user_id.isalnum():
        return "Ogiltigt ID", 400
    state = request.get_json()
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO reading_state (id, state)
        VALUES (%s, %s)
        ON CONFLICT (id) DO UPDATE SET state = EXCLUDED.state
    """, (user_id, json.dumps(state)))
    cur.close()
    conn.close()
    return jsonify({"ok": True})


with app.app_context():
    init_db()

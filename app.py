from flask import Flask, render_template, request, jsonify
import sqlite3
import json

app = Flask(__name__)
DB_FILE = "wages.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS app_state (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            data TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/data", methods=["GET"])
def get_data():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT data FROM app_state WHERE id = 1")
    row = cur.fetchone()
    conn.close()
    if row:
        return jsonify(json.loads(row[0]))
    return jsonify(None)

@app.route("/api/data", methods=["POST"])
def save_data():
    payload = request.get_json()
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO app_state (id, data) VALUES (1, ?)
        ON CONFLICT(id) DO UPDATE SET data = excluded.data
    """, (json.dumps(payload),))
    conn.commit()
    conn.close()
    return jsonify({"status": "saved"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)